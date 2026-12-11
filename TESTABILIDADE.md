# Etapa 6 – Testabilidade

## 1. Caso escolhido

**Unidade:** `Arrow.now()` e `Arrow.utcnow()`, em `arrow/arrow.py` (linhas 182–233).

**Por que este caso:** os dois métodos obtêm o instante atual diretamente de
`datetime.now(...)`, sem nenhum ponto de injeção. Por isso os testes existentes não conseguem
afirmar um valor exato: eles comparam o resultado com o relógio real usando uma tolerância de
10 segundos (`tests/utils.py:assert_datetime_equality`). O comportamento é observável, mas não é
**isolável** nem **determinístico**.

Esse caso foi escolhido em vez de `DateTimeFormatter._format_token` (CC 43) porque `_format_token`
é grande, porém testável isoladamente: os testes já o chamam diretamente com `(dt, token)`. A
dificuldade de `now`/`utcnow` é de **seam** (ponto de substituição), não de tamanho.
`ArrowFactory.get` (CC 28) seria outro candidato, mas seu acoplamento inclui parser, locales e
relógio; a injeção do relógio é uma melhoria menor e um pré-requisito para testá-lo de forma
determinística.

### Evidência nos testes atuais

```python
# tests/test_arrow.py:108
def test_now(self):
    result = arrow.Arrow.now()
    assert_datetime_equality(result._datetime, datetime.now().astimezone())

# tests/test_arrow.py:113
def test_utcnow(self):
    result = arrow.Arrow.utcnow()
    assert_datetime_equality(
        result._datetime, datetime.now(timezone.utc).replace(tzinfo=timezone.utc)
    )
    assert result.fold == 0
```

```python
# tests/test_factory.py:377
def test_utcnow(self):
    assert_datetime_equality(
        self.factory.utcnow()._datetime,
        datetime.now(timezone.utc),
    )
```

O oráculo é o **mesmo relógio global** que a implementação usa, com margem de 10 s. O teste passa
na maioria das execuções, mas não prova que o instante retornado é o instante certo: ele apenas
prova que os dois relógios estão próximos. Além disso, `now()` sem argumento depende do fuso local
da máquina, o que varia entre ambientes.

## 2. Diagnóstico

### O que dificulta o teste

1. **Dependência global oculta:** `datetime.now()` é uma chamada estática ao relógio do processo.
   Não há parâmetro, atributo ou colaborador que o teste possa substituir sem `monkeypatch`.
2. **Duas responsabilidades no mesmo método:** obter o instante, resolver o fuso local e construir
   o `Arrow`. O teste unitário de conversão de fuso fica acoplado à leitura do relógio.
3. **Oráculo por tolerância:** como o instante não é controlado, o teste não pode usar igualdade
   exata; precisa de `within=10`, o que mascara erros pequenos e pode falhar se o relógio da
   máquina mudar entre as duas leituras.
4. **Dependência do ambiente:** `now()` sem `tzinfo` usa o fuso local; o resultado muda conforme a
   máquina/CI. `utcnow()` é mais estável, mas ainda depende do relógio real.
5. **Efeito dominó:** `ArrowFactory.utcnow()` e `ArrowFactory.now()` apenas delegam para
   `Arrow.utcnow()`/`Arrow.now()`; a falta de seam se propaga para a API pública, e os testes de
   sistema também precisam de tolerância.

### Princípios de projeto envolvidos

- **Dependency Inversion Principle (DIP):** a política de alto nível (`Arrow`) depende de uma
  chamada concreta e global (`datetime.now`), em vez de uma abstração de relógio que possa ser
  fornecida pela aplicação ou pelo teste.
- **Single Responsibility Principle (SRP):** o método mistura aquisição de tempo, resolução de
  fuso e construção do objeto.
- **Explicit Dependencies Principle:** a dependência temporal não aparece na assinatura; está
  escondida no corpo.
- **Testability seam (Feathers):** não existe ponto de substituição do relógio sem alterar o
  código de produção ou usar patch global.

Não se trata de um problema de complexidade ciclomática: `utcnow` tem CC 1. O problema é de
**acoplamento temporal** e falta de injeção.

## 3. Refatoração proposta

### Antes

```python
# arrow/arrow.py (trecho atual, sem docstrings)

@classmethod
def now(cls, tzinfo: Optional[dt_tzinfo] = None) -> "Arrow":
    if tzinfo is None:
        tzinfo = dt_datetime.now().astimezone().tzinfo

    dt = dt_datetime.now(tzinfo)

    return cls(
        dt.year,
        dt.month,
        dt.day,
        dt.hour,
        dt.minute,
        dt.second,
        dt.microsecond,
        dt.tzinfo,
        fold=getattr(dt, "fold", 0),
    )


@classmethod
def utcnow(cls) -> "Arrow":
    dt = dt_datetime.now(timezone.utc)

    return cls(
        dt.year,
        dt.month,
        dt.day,
        dt.hour,
        dt.minute,
        dt.second,
        dt.microsecond,
        dt.tzinfo,
        fold=getattr(dt, "fold", 0),
    )
```

### Depois

```python
# arrow/arrow.py — novo tipo e relógio padrão, no nível do módulo
from typing import Callable

Clock = Callable[[], dt_datetime]


def system_utcnow() -> dt_datetime:
    """Relógio de produção: instante atual, consciente de fuso, em UTC."""
    return dt_datetime.now(timezone.utc)


@classmethod
def now(
    cls,
    tzinfo: Optional[dt_tzinfo] = None,
    *,
    clock: Clock = system_utcnow,
) -> "Arrow":
    current = clock()
    if current.tzinfo is None:
        raise ValueError("clock must return a timezone-aware datetime")

    current = current.astimezone(timezone.utc)

    if tzinfo is None:
        tzinfo = current.astimezone().tzinfo

    dt = current.astimezone(tzinfo)

    return cls(
        dt.year,
        dt.month,
        dt.day,
        dt.hour,
        dt.minute,
        dt.second,
        dt.microsecond,
        dt.tzinfo,
        fold=getattr(dt, "fold", 0),
    )


@classmethod
def utcnow(cls, *, clock: Clock = system_utcnow) -> "Arrow":
    current = clock()
    if current.tzinfo is None:
        raise ValueError("clock must return a timezone-aware datetime")

    dt = current.astimezone(timezone.utc)

    return cls(
        dt.year,
        dt.month,
        dt.day,
        dt.hour,
        dt.minute,
        dt.second,
        dt.microsecond,
        dt.tzinfo,
        fold=getattr(dt, "fold", 0),
    )
```

### Propagação para a fábrica (necessária para testes de sistema determinísticos)

```python
# arrow/factory.py
from arrow.arrow import Arrow, Clock, system_utcnow


class ArrowFactory:
    def __init__(
        self,
        type: Type[Arrow] = Arrow,
        *,
        clock: Clock = system_utcnow,
    ) -> None:
        self.type = type
        self.clock = clock

    def utcnow(self) -> Arrow:
        return self.type.utcnow(clock=self.clock)

    def now(self, tz: Optional[TZ_EXPR] = None) -> Arrow:
        if tz is None:
            tz = self.clock().astimezone().tzinfo
        elif not isinstance(tz, dt_tzinfo):
            tz = parser.TzinfoParser.parse(tz)

        return self.type.now(tz, clock=self.clock)
```

A assinatura usa parâmetro **keyword-only** (`*`), preservando todas as chamadas existentes:
`Arrow.utcnow()`, `Arrow.now(ZoneInfo(...))` e `ArrowFactory()` continuam funcionando. O relógio só
é injetado quando o teste precisa de um instante fixo.

### Decisões de projeto

- **Injeção de dependência por parâmetro:** o relógio é explícito na assinatura, sem estado global
  mutável e sem `monkeypatch` de `datetime`.
- **Padrão compatível:** `system_utcnow` é o comportamento de produção; o teste passa
  `clock=lambda: FIXED_UTC`.
- **Contrato claro:** o relógio deve devolver `datetime` com `tzinfo`; um valor naive gera
  `ValueError` em vez de ser interpretado silenciosamente como hora local.
- **SRP:** `now`/`utcnow` passam a receber o instante pronto e cuidar apenas da conversão e da
  construção; a leitura do relógio fica no `Clock`.

**Alternativa descartada:** usar `freezegun`/`time-machine` ou `mocker.patch` em
`arrow.arrow.dt_datetime`. Isso funciona sem alterar a produção, mas adiciona dependência de teste
e acopla o teste a um nome interno; não cria um seam de projeto nem melhora a testabilidade para
quem usa a biblioteca.

## 4. Esboço dos testes que passam a ser possíveis

```python
# tests/test_arrow_clock.py
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import pytest

from arrow import Arrow, ArrowFactory

FIXED_UTC = datetime(2024, 1, 15, 12, 0, 0, 123456, tzinfo=timezone.utc)


def fixed_clock() -> datetime:
    return FIXED_UTC


def test_utcnow_uses_the_injected_clock():
    result = Arrow.utcnow(clock=fixed_clock)

    assert result == Arrow(2024, 1, 15, 12, 0, 0, 123456, tzinfo=timezone.utc)
    assert result.fold == 0


def test_now_converts_the_injected_instant_to_the_target_zone():
    result = Arrow.now(ZoneInfo("America/New_York"), clock=fixed_clock)

    assert result == Arrow(
        2024, 1, 15, 7, 0, 0, 123456, tzinfo=ZoneInfo("America/New_York")
    )


def test_factory_utcnow_uses_the_injected_clock():
    factory = ArrowFactory(clock=fixed_clock)

    assert factory.utcnow() == Arrow(
        2024, 1, 15, 12, 0, 0, 123456, tzinfo=timezone.utc
    )


def test_clock_must_return_an_aware_datetime():
    with pytest.raises(ValueError, match="timezone-aware"):
        Arrow.utcnow(clock=lambda: datetime(2024, 1, 15, 12, 0))
```

### Antes e depois do oráculo

```python
# Antes: tolerância de 10 s contra o relógio real
assert_datetime_equality(
    result._datetime,
    datetime.now(timezone.utc),
)

# Depois: igualdade exata contra um instante conhecido
assert result == Arrow(2024, 1, 15, 12, 0, 0, 123456, tzinfo=timezone.utc)
```

O novo teste é de **unidade de verdade**: não lê o relógio, não depende do fuso da máquina (no
caso de `utcnow`) e não precisa de tolerância. O caso de `now` com `ZoneInfo` também fica
determinístico, pois o instante e o fuso são explícitos.

## 5. O que melhora e o que continua fora do escopo

**Ganhos**

- Elimina a dependência oculta do relógio nos testes de `Arrow` e `ArrowFactory`.
- Permite afirmar o valor exato, inclusive microssegundos; com um instante ambíguo, o mesmo seam
  permite testar `fold` de forma determinística.
- Torna testável a conversão de um instante controlado para qualquer fuso, sem depender da máquina.
- Remove a necessidade de `freezegun`/`time-machine` ou de patch global de `datetime`.
- Mantém o comportamento de produção por padrão.

**Riscos e cuidados**

- A API pública ganha um parâmetro opcional; é uma mudança compatível, mas precisa ser documentada.
- O contrato de `Clock` deve ser respeitado; o `ValueError` para `datetime` naive evita surpresas.
- `astimezone()` e `fold` em horários ambíguos devem ser cobertos pelos testes de DST já
  existentes; a refatoração não deve alterar o resultado nesses casos.
- O fuso local padrão de `now()` continua dependendo do ambiente; para testá-lo de forma
  totalmente determinística, seria necessário injetar também o provedor de fuso local (fora do
  escopo mínimo desta proposta).

## 6. Como validar a proposta

1. Aplicar a refatoração em `arrow/arrow.py` e, para os testes de sistema, propagar o relógio em
   `arrow/factory.py`.
2. Adicionar `tests/test_arrow_clock.py` com os quatro casos acima.
3. Rodar a suíte completa com `.venv/bin/python -m pytest`; os testes antigos devem continuar
   passando sem alteração, pois o relógio padrão é o mesmo.
4. Conferir a cobertura: a execução completa deve continuar acima do limite de 99 % do projeto, e
   os novos branches (relógio aware/naive, `now` com e sem fuso) devem ser exercitados. A linha de
   base da Etapa 3 é 1.865 testes, C0 99,91 % e C1 100 %.
5. Verificar explicitamente os testes de DST/`fold` já existentes em `tests/test_arrow.py`
   (`TestArrowFalsePositiveDst`, `TestArrowShift`), que exercitam horários ambíguos e imaginários.

> Esta etapa é uma **proposta**: nenhum código de produção ou teste foi alterado. A refatoração
> preserva a API pública existente e pode ser aplicada de forma incremental.
