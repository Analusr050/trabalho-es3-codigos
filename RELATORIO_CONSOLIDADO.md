# Trabalho Prático de Testes — Relatório Consolidado

**Projeto:** `arrow` — biblioteca Python para datas e horários  
**Etapas reunidas:** 2 (pirâmide de testes), 3 (cobertura C0/C1), 4 (métricas de projeto), 5 (leitura qualitativa), 6 (testabilidade) e 7 (novos testes)  
**Data:** 10 de dezembro de 2026  
**Ambiente de medição:** Python 3.12.3 · arrow 1.4.0 · pytest 9.2.0

## Visão geral dos resultados

| Etapa | Entrega | Resultado principal |
|---|---|---|
| 2 | Classificação na pirâmide | 669 métodos: 548 de unidade (81,9 %), 69 de integração (10,3 %) e 52 de sistema (7,8 %) |
| 3 | Cobertura de comandos e branches | 1.865 testes; C0 99,91 %, C1 100 % e cobertura combinada 99,93 % |
| 4 | LCOM, CBO e complexidade ciclomática | 93 classes e 146 métodos; CC média 3,84 e máxima 43; `Arrow` com LCOM1 616 e CBO 16 |
| 5 | Leitura qualitativa de 18 testes | 1.214 casos executados; FIRST com ressalvas de repetibilidade; 4 testes usam dublês |
| 6 | Diagnóstico de testabilidade | Proposta de injeção de `Clock` em `Arrow.now`/`Arrow.utcnow` e teste determinístico |
| 7 | Contribuição com novos testes | 8 testes determinísticos para `now`/`utcnow`; 1.873 testes aprovados e cobertura inalterada (99,91 % C0, 100 % C1) |

## Organização deste documento

Os capítulos a seguir reproduzem integralmente os relatórios produzidos para as Etapas 2 a 7. Cada
etapa começa em uma nova página e mantém as tabelas, os trechos de código e as referências de
arquivo e linha dos documentos originais. Os artefatos de apoio (CSVs de métricas, script do
analisador e relatórios HTML/XML de cobertura) permanecem no diretório `arrow/`.

## Sumário

[TOC]

---

# Etapa 2 – Pirâmide de testes

Classificação dos testes do projeto **arrow** (`tests/`) em testes de **unidade**, **integração** e **sistema**.

> Projeto: biblioteca Python `arrow` (datas e horários). Não há interface gráfica, banco de dados nem
> serviços externos; portanto a pirâmide se aplica ao que a biblioteca expõe: classes internas,
> integração entre módulos e a API pública usada por quem consome o pacote.

## 1. Critérios adotados

| Nível | Definição aplicada neste projeto |
|---|---|
| **Unidade** | Exercita **um único componente** (classe, função ou método, inclusive privado) de forma isolada. Usa apenas tipos da biblioteca padrão, dados de entrada fixos ou dublês (`mocker`). Uma falha aponta diretamente para uma unidade. |
| **Integração** | Exercita a **interação entre dois ou mais componentes internos** (`Arrow` ↔ `locales`, `Parser` ↔ `Formatter`, `Factory` ↔ `Parser` ↔ `Arrow`, `api` ↔ `factory`) ou a integração com **biblioteca/recurso externo** que é o objeto do teste (banco de fusos `zoneinfo`/`tzdata`, `dateutil`, `pytz`, `simplejson`, `dateparser`). |
| **Sistema** | Exercita o **fluxo completo pela API pública**, de ponta a ponta (entrada bruta → objeto final), ou valida **globalmente** o sistema inteiro (consistência de todo o catálogo de locales). É o teste que um usuário da biblioteca faria. |

Como o projeto é uma biblioteca, os testes de sistema são mais rasos que em uma aplicação: não há
UI, rede ou persistência. O valor de sistema está no encadeamento `entrada → parser → Arrow` e na
validação global dos dados.

## 2. Resumo quantitativo

Contagem por **métodos de teste** (cada método parametrizado pode gerar várias execuções; por
exemplo, os testes de fuso são parametrizados sobre centenas de zonas, o que amplia bastante o
número executado pelo pytest).

**Versão de referência:** as contagens desta etapa foram feitas sobre o código da versão **1.4.0**
(commit `2c1f518`), que é a versão fixada para o trabalho. Uma versão anterior deste relatório
trazia 708 métodos; a diferença de 39 vinha de testes de locale que existem apenas na branch
`master`, posterior à 1.4.0, e não no código analisado.

| Arquivo | Unidade | Integração | Sistema | Total |
|---|---:|---:|---:|---:|
| `tests/test_api.py` | 3 | 1 | 0 | 4 |
| `tests/test_arrow.py` | 165 | 60 | 0 | 225 |
| `tests/test_factory.py` | 0 | 0 | 49 | 49 |
| `tests/test_formatter.py` | 25 | 1 | 0 | 26 |
| `tests/test_locales.py` | 231 | 1 | 3 | 235 |
| `tests/test_parser.py` | 119 | 6 | 0 | 125 |
| `tests/test_util.py` | 5 | 0 | 0 | 5 |
| **Total** | **548** | **69** | **52** | **669** |
| **Proporção** | **81,9 %** | **10,3 %** | **7,8 %** | 100 % |

A base é larga e concentra a maior parte dos testes em unidades, o que é coerente com uma
biblioteca de utilitários: a maior parte dos comportamentos é determinística e testável sem
infraestrutura. O topo é pequeno porque “sistema” aqui significa apenas o fluxo da API pública.

## 3. Classificação detalhada

### 3.1 `tests/test_api.py` – fachada pública (`arrow/api.py`)

| Classe / método | Testes | Nível | Justificativa |
|---|---:|---|---|
| `TestModule.test_get`, `test_utcnow`, `test_now` | 3 | Unidade | Verificam apenas a delegação da fachada para `_factory`, com `mocker.patch`; o colaborador é substituído por um dublê. |
| `TestModule.test_factory` | 1 | Integração | Constrói um `ArrowFactory` real e verifica a criação de `Arrow` customizada: `api` + `factory` + `Arrow`. |

### 3.2 `tests/test_arrow.py` – classe `Arrow`

| Classe | Testes | Nível | Observação |
|---|---:|---|---|
| `TestTestArrowInit` | 5 un. / 1 int. | Unidade / Integração | Valida a construção de `Arrow`; `test_init_pytz_timezone` é integração com `pytz`. |
| `TestTestArrowFactory` | 10 | Unidade | Fábricas de classe (`now`, `utcnow`, `fromtimestamp`, `fromdatetime`, ...) de um único componente. |
| `TestTestArrowRepresentation` | 7 | Unidade | `repr`, `str`, `hash`, `format`, `clone`. |
| `TestArrowAttribute` | 12 | Unidade | Propriedades (`week`, `quarter`, `fold`, `ambiguous`, ...). |
| `TestArrowComparison` | 6 | Unidade | Operadores de comparação. |
| `TestArrowMath` | 9 | Unidade | `+`, `-` com `timedelta`/`datetime`/`Arrow`. |
| `TestArrowDatetimeInterface` | 16 un. / 1 int. | Unidade / Integração | Delegação à interface de `datetime`; `test_simplejson` integra com `simplejson`. |
| `TestArrowFalsePositiveDst` | 1 | Unidade | Regressão de DST na construção de `Arrow`. |
| `TestArrowConversion` | 8 | Integração | `to()` resolvido contra o banco real de fusos em várias zonas e transições de DST. |
| `TestArrowPickling` | 1 | Unidade | Serialização/desserialização do objeto. |
| `TestArrowReplace` | 9 | Unidade | Substituição de atributos e validações. |
| `TestArrowShift` | 9 | Unidade | Deslocamentos, incluindo checagem de datetimes imaginários. |
| `TestArrowRange` | 18 | Unidade | Geração de intervalos por unidade de tempo. |
| `TestArrowSpanRange` | 18 | Unidade | Intervalos e limites (`bounds`, `exact`). |
| `TestArrowInterval` | 4 | Unidade | `interval()`. |
| `TestArrowSpan` | 28 | Unidade | `span()`, `floor()`, `ceil()`. |
| `TestArrowHumanize` | 25 | Integração | `Arrow` + mecanismo de locales (`humanize` seleciona e usa o locale). |
| `TestArrowHumanizeTestsWithLocale` | 3 | Integração | `humanize` com locale explícito (`ru`). |
| `TestArrowDehumanize` | 22 | Integração | Ida e volta `humanize` → `dehumanize` sobre vários locales. |
| `TestArrowIsBetween` | 9 | Unidade | Comparação de intervalos. |
| `TestArrowUtil` | 3 | Unidade | Métodos auxiliares privados (`_get_datetime`, `_get_tzinfo`, `_get_iteration_params`). |

### 3.3 `tests/test_factory.py` – `ArrowFactory` / `arrow.get`

| Classe | Testes | Nível | Justificativa |
|---|---:|---|---|
| `TestGet` | 45 | Sistema | Percorre o fluxo público completo: entrada em dezenas de formatos (timestamp, `datetime`, `date`, ISO, string + formato, kwargs, locale, `tzinfo`) → `parser`/`factory` → `Arrow`. Inclui integração opcional com `dateparser`. |
| `TestUtcNow` | 1 | Sistema | Endpoint público `factory.utcnow()` ponta a ponta. |
| `TestNow` | 3 | Sistema | Endpoint público `factory.now()` com e sem fuso. |

### 3.4 `tests/test_formatter.py` – `DateTimeFormatter`

| Classe / método | Testes | Nível | Justificativa |
|---|---:|---|---|
| `TestFormatterFormatToken` (exceto `test_timezone_formatter`) | 14 | Unidade | Tokens de formatação (`YYYY`, `MM`, `SSSSSS`, escapes, ...) sobre um único componente. |
| `TestFormatterFormatToken.test_timezone_formatter` | 1 | Integração | Parametrizado sobre todas as zonas de `zoneinfo`/`dateutil`: valida a abreviação contra o banco real de fusos. |
| `TestFormatterBuiltinFormats` | 11 | Unidade | Formatos prontos (ATOM, RFC 822/2822/3339, RSS, W3C, ...) com saída esperada fixa. |

### 3.5 `tests/test_locales.py` – catálogo de locales

| Classe | Testes | Nível | Justificativa |
|---|---:|---|---|
| 67 classes `Test<Idioma>Locale` (English, Portuguese, Russian, Czech, Thai, ...) | 228 | Unidade | Cada classe testa **um** locale isoladamente (`describe`, `_format_timeframe`, `_format_relative`, plurais, meses, dias). |
| `TestModule.test_get_locale`, `test_get_locale_by_class_name`, `test_locales` | 3 | Unidade | Funções do módulo `locales`, com o mapa de locales substituído por dublês. |
| `TestCustomLocale.test_custom_locale_subclass` | 1 | Integração | Registro e resolução de um locale customizado no mapa real (`Locale` + `get_locale`). |
| `TestLocaleValidation` (3 métodos) | 3 | Sistema | Varre **todos** os locales do sistema e valida integridade global (tamanhos de listas, entradas vazias, nomes duplicados). Falha aqui indica inconsistência do catálogo como um todo. |

### 3.6 `tests/test_parser.py` – `DateTimeParser` / `TzinfoParser`

| Classe | Testes | Nível | Justificativa |
|---|---:|---|---|
| `TestDateTimeParser` | 10 | Unidade | `_parse_multiformat`, `_parse_token` e cache; colaboradores internos substituídos por `mocker`. |
| `TestDateTimeParserParse` | 34 | Unidade | `parse()` com formatos, tokens, timestamps, arredondamento, pontuação, espaços e erros. |
| `TestDateTimeParserRegex` | 19 | Unidade | Regex de tokens (`_FORMAT_RE`). |
| `TestDateTimeParserISO` | 30 | Unidade | `parse_iso()` e variantes ISO. |
| `TestTzinfoParser` | 6 | Integração | Resolução de nomes de fuso contra o banco real de timezones (`zoneinfo`/`dateutil`). |
| `TestDateTimeParserMonthName` | 8 | Unidade | Nomes de meses. |
| `TestDateTimeParserMeridians` | 6 | Unidade | AM/PM. |
| `TestDateTimeParserMonthOrdinalDay` | 4 | Unidade | Dia ordinal do mês (`Do`). |
| `TestDateTimeParserSearchDate` | 6 | Unidade | Busca de data em texto livre. |
| `TestFuzzInput` | 2 | Unidade | Regressões de entradas malformadas que não devem estourar exceções inesperadas. |

### 3.7 `tests/test_util.py` – funções utilitárias

| Classe | Testes | Nível | Justificativa |
|---|---:|---|---|
| `TestUtil` | 5 | Unidade | `next_weekday`, `is_timestamp`, `validate_ordinal`, `normalize_timestamp`, `iso_to_gregorian`: funções puras, sem colaboradores. |

### 3.8 Arquivos de infraestrutura

| Arquivo | Papel |
|---|---|
| `tests/conftest.py` | Fixtures compartilhadas (`time_utcnow`, `arrow_formatter`, `dt_parser`, `lang_locale`, ...). **Não contém testes.** |
| `tests/utils.py` | Auxiliares de asserção e geração da lista de fusos (`assert_datetime_equality`, `make_full_tz_list`). **Não contém testes.** |
| `tests/__init__.py` | Torna `tests` um pacote. **Não contém testes.** |

## 4. Casos de fronteira e decisões

- **Uso de `zoneinfo`/`tzdata`:** presença do banco de fusos como *dado de entrada* não torna o
  teste de integração por si só; caso contrário quase todo o `test_arrow.py` seria de integração.
  A classificação como integração foi reservada para quando o comportamento testado **é** a
  interação com o recurso externo (resolução de nome de fuso em `TzinfoParser`, conversão `to()`
  entre zonas reais, abreviações de fuso no formatter, `pytz` → `Arrow`).
- **`mocker`:** o uso de dublês indica isolamento, logo unidade (fachada `api`, cache e
  multiformato do parser, mapa de locales). A exceção é `test_factory`, que usa objetos reais.
- **`TestGet` como sistema:** `ArrowFactory.get()` é o equivalente a `arrow.get()`, o principal
  ponto de entrada público. O teste atravessa parser, validações e construção do `Arrow`, ou seja,
  o fluxo completo do produto.
- **`TestLocaleValidation` como sistema:** não é ponta a ponta de uma entrada, mas é a única
  verificação **global** do sistema (todos os locales), funcionando como teste de aceitação dos
  dados que a biblioteca entrega.
- **`humanize`/`dehumanize`:** apesar de serem métodos de `Arrow`, dependem do subsistema de
  locales e, no caso de `dehumanize`, de uma ida e volta entre dois recursos; por isso foram
  classificados como integração.
- **Testes de fumaça/regressão:** `TestFuzzInput`, `TestArrowFalsePositiveDst` e demais regressões
  de issues continuam no nível da unidade que exercitam, pois não mudam o escopo do teste.

## 5. Leitura da pirâmide

```
        /\        Sistema     52  ( 7,8 %)  fluxo da API pública e validação global
       /  \
      /----\      Integração  69  (10,3 %)  Arrow↔locales, Parser↔Formatter, tz DB, libs externas
     /      \
    /--------\    Unidade    548  (81,9 %)  classes e funções isoladas
```

- A distribuição tem **base larga**, como recomenda a pirâmide: a maioria dos defeitos pode ser
  localizada por um teste rápido e determinístico.
- O nível de integração cobre exatamente os pontos de acoplamento do projeto (locales, parser,
  formatter, fusos e bibliotecas de terceiros), que é onde os defeitos costumam escapar dos testes
  unitários.
- O nível de sistema é deliberadamente pequeno: em uma biblioteca, o “sistema” é a API pública, e
  os 52 testes de `test_factory.py` mais a validação global de locales já cobrem esse papel.
- **Limitação inerente:** por ser biblioteca, não existem testes de sistema com UI, rede ou banco
  de dados. Caso o projeto evoluísse para um serviço, seria necessário acrescentar testes
  ponta a ponta de API/CLI, que hoje não têm equivalente.

### Possível evolução (não implementada)

Para tornar a classificação executável, poderiam ser adicionados marcadores do pytest
(`unit`, `integration`, `system`) em `setup.cfg`/`pyproject.toml`, permitindo rodar cada nível
separadamente (`pytest -m unit`, etc.). A classificação acima serve de mapa para essa marcação.

---

# Etapa 3 – Cobertura de testes (C0 e C1)

Medição da cobertura de **comandos (C0)** e de **branches/decisões (C1)** do projeto **arrow**,
executada sobre a suíte completa em `tests/`.

## 1. Ferramenta e configuração

- **Ferramenta:** [`pytest-cov`](https://pytest-cov.readthedocs.io/) (plugin do pytest para o
  [`coverage.py`](https://coverage.readthedocs.io/)).
- **Configuração já existente no projeto** (`tox.ini`, seção `[pytest]`):

  ```ini
  addopts = -v --cov-branch --cov=arrow --cov-fail-under=99 --cov-report=term-missing --cov-report=xml --junitxml=junit.xml -o junit_family=legacy
  ```

  Ou seja, o projeto já roda em modo **branch** (`--cov-branch`), mede apenas o pacote `arrow`
  (`--cov=arrow`) e **falha o build se a cobertura total ficar abaixo de 99 %**
  (`--cov-fail-under=99`). O CI (`.github/workflows/continuous_integration.yml`) envia
  `coverage.xml` ao Codecov.

- **Ambiente usado:** Python 3.12.3, `arrow 1.4.0`, `pytest 9.2.0`, em um virtualenv local
  (`.venv`, fora do repositório do Arrow). O registro completo (interpretador, commit, pacotes e
  SHA-256 dos arquivos analisados) está em `analise/ambiente.txt`.

## 2. Como reproduzir

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e "arrow[test]"
cd arrow
COVERAGE_FILE=../analise/.coverage ../.venv/bin/python -m pytest -v \
    -o addopts="" --cov-branch --cov=arrow --cov-fail-under=99 \
    --cov-report=term-missing \
    --cov-report=xml:../analise/cobertura.xml \
    --cov-report=json:../analise/coverage.json \
    -o junit_family=legacy --junitxml=../analise/resultados.xml 2>&1 \
    | tee ../analise/suite.log
```

O `-o addopts=""` desativa o `addopts` do `tox.ini` para que os relatórios não sobrescrevam
arquivos do clone do Arrow; as mesmas opções são passadas explicitamente. Os artefatos ficam em
`trabalho-es3/analise/`: `suite.log` (saída completa, um teste por linha), `resultados.xml`
(JUnit), `cobertura.xml` (Cobertura/Codecov), `coverage.json` (dados brutos), `.coverage` (base do
coverage.py) e `cobertura-classes.csv` (C0 por classe, gerado por `scripts/cobertura_classe.py`).
O termo exibe a tabela com as colunas `Stmts`, `Miss`, `Branch` e `BrPart`.

## 3. Resultado da execução

| Métrica | Resultado |
|---|---|
| Testes executados | **1865 passed** (0 failed, 0 skipped) |
| Tempo | 43,76 s |
| Avisos | 1 (`DeprecationWarning` de `dateutil.zoneinfo` em `tests/utils.py`) |
| Cobertura de comandos (**C0**) | **99,91 %** (2313 de 2315 comandos) |
| Cobertura de branches (**C1**) | **100,00 %** (692 de 692 branches) |
| Cobertura combinada (coverage.py) | **99,93 %** |
| Limite mínimo configurado | 99 % — **atingido** |

### C0 × C1

- **C0 (comandos/instruções):** `(2313 / 2315) × 100 = 99,91 %`. Apenas 2 comandos nunca foram
  executados.
- **C1 (branches):** `(692 / 692) × 100 = 100 %`. Todas as decisões (`if`/`try`/laços) tiveram os
  dois caminhos exercitados; `BrPart = 0` (nenhum branch parcialmente coberto).

> A cobertura combinada de 99,93 % é a média ponderada usada pelo coverage.py
> (`(comandos cobertos + branches cobertos) / (total de comandos + total de branches)`), por isso
> fica entre C0 e C1.

## 4. Cobertura por arquivo

| Arquivo | Comandos | Não cobertos | **C0** | Branches | Parciais | **C1** |
|---|---:|---:|---:|---:|---:|---:|
| `arrow/__init__.py` | 7 | 0 | 100,00 % | 0 | 0 | 100,00 % |
| `arrow/_version.py` | 1 | 0 | 100,00 % | 0 | 0 | 100,00 % |
| `arrow/api.py` | 20 | 0 | 100,00 % | 0 | 0 | 100,00 % |
| `arrow/arrow.py` | 563 | 0 | 100,00 % | 240 | 0 | 100,00 % |
| `arrow/constants.py` | 12 | 0 | 100,00 % | 0 | 0 | 100,00 % |
| `arrow/factory.py` | 80 | 0 | 100,00 % | 50 | 0 | 100,00 % |
| `arrow/formatter.py` | 101 | 0 | 100,00 % | 70 | 0 | 100,00 % |
| `arrow/locales.py` | 1176 | 0 | 100,00 % | 176 | 0 | 100,00 % |
| `arrow/parser.py` | 310 | 2 | 99,35 % | 134 | 0 | 100,00 % |
| `arrow/util.py` | 45 | 0 | 100,00 % | 22 | 0 | 100,00 % |
| **TOTAL** | **2315** | **2** | **99,91 %** | **692** | **0** | **100,00 %** |

## 5. Comandos não cobertos

A única lacuna de C0 está em `arrow/parser.py`, linhas **28–29**:

```python
try:
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
except ImportError:
    from backports.zoneinfo import ZoneInfo, ZoneInfoNotFoundError  # linhas 28-29
```

**Motivo:** é o *fallback* para Python < 3.9, quando `zoneinfo` ainda não fazia parte da biblioteca
padrão. No Python 3.12 usado na medição, o `import` da linha 27 sempre funciona, então o `except`
nunca é executado. O trecho é legítimo e necessário: o projeto declara suporte a Python ≥ 3.8
(`requires-python = ">=3.8"` e `envlist` do tox com `py38`), e em Python 3.8 essas linhas seriam
cobertas. Não é, portanto, código morto nem uma falha de teste.

Além disso, o relatório contabiliza **159 linhas excluídas** (`excluded_lines`) por decisão de
configuração/`# pragma: no cover`: sobrecargas de tipagem (`@overload` com corpo `...`) em
`api.py` (50 linhas), `factory.py` (47) e `parser.py` (54), além de blocos defensivos específicos
de plataforma em `arrow.py` (5) e `constants.py` (3). Essas linhas não entram no denominador de
C0/C1.

## 6. Leitura dos resultados

- **C0 de 99,91 %** mostra que praticamente todo o código de produção é executado pela suíte.
- **C1 de 100 %** é o resultado mais forte: não há decisão com apenas um dos caminhos testados,
  o que reduz o risco de defeitos em casos de borda (`if`/`else`, `try`/`except`, laços).
- O projeto já **impõe 99 %** como porta de qualidade no `tox.ini`; a execução passou com folga.
- **Limitação:** cobertura alta não mede a qualidade das asserções — um teste pode executar a linha
  sem verificar o resultado. A Etapa 2 (pirâmide) e a revisão dos testes complementam essa leitura.
- **Limitação ambiental:** a medição foi feita apenas em Python 3.12. Nos demais interpretadores do
  `envlist`, os números podem variar pontualmente por causa de ramos específicos de versão (como o
  `fallback` de `zoneinfo`); o CI do projeto executa a matriz completa.

---

# Etapa 4 – Métricas de projeto

Cálculo de **LCOM** (Lack of Cohesion of Methods), **CBO** (Coupling Between Objects) e
**complexidade ciclomática (CC)** dos métodos das classes de produção do pacote `arrow`.

## 1. Escopo e unidades de análise

A linguagem é Python e o projeto **tem classes**, então não foi necessário propor uma unidade
equivalente: a unidade é a própria classe. Foram analisados os 10 módulos de `arrow/*.py`,
totalizando:

| Item | Quantidade |
|---|---:|
| Classes | 93 |
| Métodos concretos | 146 |
| Classes com ≥ 2 métodos (LCOM definido) | 15 |
| Classes sem métodos (apenas dados/herança/tipos) | 55 |

As 93 classes se dividem em:

- **6 classes comportamentais principais:** `Arrow`, `ArrowFactory`, `DateTimeFormatter`,
  `Locale`, `DateTimeParser` e `TzinfoParser`.
- **84 subclasses de `Locale`:** quase todas apenas declaram tabelas de tradução (nomes de meses,
  dias, plurais). 52 não têm métodos próprios; as demais têm de 1 a 3 métodos.
- **3 classes auxiliares sem comportamento:** `ParserError`, `ParserMatchError` e `_Parts`
  (`TypedDict`).

Para classes com menos de 2 métodos o LCOM não é definido (não há pares de métodos); elas
aparecem no CSV com o campo vazio. As subclasses de locale são tratadas como **unidades de dados**:
o CBO mede basicamente a herança (`Locale`) e a CC reflete os poucos métodos sobrescritos.

## 2. Definições adotadas

### LCOM (Chidamber & Kemerer, LCOM1)

Para uma classe com `m` métodos e um conjunto `A(mi)` de atributos usados pelo método `mi`:

- `P` = número de pares de métodos com `A(mi) ∩ A(mj) = ∅`;
- `Q` = número de pares que compartilham ao menos um atributo;
- **LCOM = max(P − Q, 0)**.

Quanto **maior**, menor a coesão. O valor cresce quadraticamente com o número de métodos, por
isso foi calculado também:

- **LCOM2** (Henderson-Sellers): `1 − (Σ|A(mi)|) / (m × |A|)`, normalizado em `[0, 1]`
  (`0` = coeso; `1` = nenhum compartilhamento);
- **LCOM4** (Hitz & Montazeri): número de componentes conexos de um grafo em que dois métodos são
  ligados se compartilham atributo **ou** se um chama o outro. `1` = classe coesa.

**Atributos considerados:** acessos via `self.x`/`cls.x` e referências a atributos declarados no
corpo da classe; chamadas de método (`self.foo()`) **não** contam como atributo. `__init__` e
demais métodos concretos entram no cálculo; sobrecargas (`@overload`) são excluídas.

### CBO (Chidamber & Kemerer)

Número de **unidades distintas** referenciadas pela classe, incluindo:

- classes bases (herança);
- classes e módulos importados efetivamente usados no corpo da classe;
- classes do próprio projeto referenciadas (ex.: `Arrow` em `ArrowFactory`);
- tipos usados apenas em anotações (a dependência de tipo também é acoplamento).

Não entram: tipos embutidos (`str`, `int`, `ValueError`, ...), helpers de tipagem (`Optional`,
`Union`, `Literal`, ...), funções soltas (`trunc`, `lru_cache`) e constantes
(`DEFAULT_LOCALE`). Em Python, um **módulo** é contado como uma unidade de acoplamento (é o
equivalente natural a uma classe em outros paradigmas); o relatório lista exatamente quais
símbolos foram contados para permitir auditoria.

### Complexidade ciclomática (CC)

Calculada pelo [`radon`](https://radon.readthedocs.io/) para cada método, pela fórmula de McCabe:

`CC = 1 + pontos de decisão`

Pontos de decisão contados: `if`/`elif`, `for`, `while`, `except`, `with`, `assert`, `and`/`or`,
condições de compreensões e expressões condicionais (ternário). Interpretação usual:
1–5 simples, 6–10 moderado, 11–20 complexo, 21–30 muito complexo, 31–40 e >40 críticos.

## 3. Como reproduzir

O analisador é o `metricas_projeto.py` do repositório do grupo
([`Analusr050/trabalho-es3-codigos`](https://github.com/Analusr050/trabalho-es3-codigos),
commit `79fc3a7`), copiado sem alterações para `scripts/metricas_projeto.py`. Ele usa apenas a
biblioteca padrão + [`radon`](https://radon.readthedocs.io/) (versão registrada: 6.0.1).

```bash
cd trabalho-es3
.venv/bin/python -m pip install radon
cd analise
../.venv/bin/python ../scripts/metricas_projeto.py \
    --src ../arrow/arrow \
    --csv metricas_classes.csv \
    --metodos metricas_metodos.csv
```

A execução é feita de dentro de `analise/` porque o script grava `metricas_resumo.json` no
diretório corrente; `--src ../arrow/arrow` aponta para o código fixado em 1.4.0, de modo que o
clone do Arrow permaneça limpo.

**Conferência da reprodução.** Os artefatos versionados no repositório do grupo foram gerados a
partir da branch `master` (que tem 2 linhas a menos em `arrow/locales.py`). Reexecutando o mesmo
script sobre a 1.4.0, o `metricas_resumo.json` sai **byte a byte idêntico**, e os dois CSVs são
idênticos em todas as colunas exceto `linha` (deslocamento causado por essas 2 linhas). Ou seja,
LCOM, CBO e CC são exatamente os mesmos nas duas versões.

Saídas geradas:

| Arquivo | Conteúdo |
|---|---|
| `metricas_classes.csv` | 93 classes com LCOM1/LCOM2/LCOM4, CBO, CC total/média/máxima, método mais complexo e lista de acoplamentos |
| `metricas_metodos.csv` | 146 métodos com a CC individual |
| `metricas_resumo.json` | versão JSON do resumo por classe |

No repositório do grupo esses três arquivos ficam na raiz; neste trabalho foram para `analise/`.

## 4. Resultados gerais

| Métrica | Valor |
|---|---:|
| Métodos analisados | 146 |
| CC total | 561 |
| CC média por método | 3,84 |
| CC máxima | 43 (`DateTimeFormatter._format_token`) |
| Métodos com CC ≥ 10 | 8 (5,5 %) |
| Métodos com CC ≤ 5 | 121 (82,9 %) |

Distribuição da complexidade ciclomática:

| Faixa de CC | Métodos | % |
|---|---:|---:|
| 1 (sem decisões) | 66 | 45,2 % |
| 2–5 | 55 | 37,7 % |
| 6–10 | 17 | 11,6 % |
| 11–20 | 3 | 2,1 % |
| > 20 | 5 | 3,4 % |

A maior parte dos métodos é simples; a complexidade está concentrada em poucos métodos de
formatação, humanização e parsing.

## 5. Classes principais

| Classe | Métodos | LCOM1 | LCOM2 | LCOM4 | CBO | CC total | CC média | CC máx. | Método mais complexo |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `Arrow` | 68 | 616 | 0,948 | 8 | 16 | 218 | 3,21 | 40 | `humanize` |
| `ArrowFactory` | 4 | 0 | 0,000 | 1 | 9 | 33 | 8,25 | 28 | `get` |
| `DateTimeFormatter` | 3 | 1 | 0,500 | 1 | 5 | 45 | 15,00 | 43 | `_format_token` |
| `DateTimeParser` | 8 | 24 | 0,839 | 1 | 9 | 91 | 11,38 | 28 | `_parse_token` |
| `Locale` | 17 | 128 | 0,920 | 9 | 0 | 33 | 1,94 | 6 | `describe_multi` |
| `TzinfoParser` | 1 | n/a | n/a | 1 | 6 | 8 | 8,00 | 8 | `parse` |

### Acoplamentos (CBO) das classes principais

| Classe | Unidades acopladas |
|---|---|
| `Arrow` (16) | `arrow.formatter`, `arrow.locales`, `arrow.parser`, `arrow.util`; `dateutil.tz`, `dateutil.relativedelta.relativedelta`; `datetime.date`, `datetime.datetime`, `datetime.time`, `datetime.timedelta`, `datetime.timezone`, `datetime.tzinfo`; `calendar`, `re`, `sys`, `time.struct_time` |
| `ArrowFactory` (9) | `Arrow`, `arrow.parser`, `calendar`, `datetime.date`, `datetime.datetime`, `datetime.timezone`, `datetime.tzinfo`, `decimal.Decimal`, `time.struct_time` |
| `DateTimeFormatter` (5) | `arrow.locales`, `datetime.datetime`, `datetime.timedelta`, `datetime.timezone`, `re` |
| `DateTimeParser` (9) | `ParserError`, `ParserMatchError`, `_Parts`, `TzinfoParser`, `arrow.locales`, `datetime.datetime`, `datetime.timedelta`, `datetime.timezone`, `re` |
| `TzinfoParser` (6) | `ParserError`, `datetime.datetime`, `datetime.timedelta`, `datetime.timezone`, `datetime.tzinfo`, `re` |
| `Locale` (0) | nenhum acoplamento de classe/módulo; usa apenas `math.trunc` e estado de módulo (`_locale_map`) |

### Leitura por classe

- **`Arrow`** – concentra o maior número de métodos e o maior LCOM1 (616), com LCOM2 de 0,948:
  é a “god class” do projeto. O LCOM4 = 8 mostra que os 68 métodos se organizam em 8 grupos
  conectados por atributos ou chamadas, em vez de um único bloco coeso. O CBO = 16 reflete a
  posição central: depende de todos os
  módulos internos, de `dateutil` e de vários tipos de `datetime`.
- **`ArrowFactory`** – LCOM1 = 0 e LCOM4 = 1: todos os métodos compartilham o atributo `type`,
  ou seja, a classe é coesa. O problema não é coesão, e sim a complexidade de `get` (CC = 28),
  que concentra toda a variedade de entradas aceitas.
- **`DateTimeFormatter`** – LCOM1 = 1 e LCOM4 = 1: classe pequena e coesa. O hotspot está em
  `_format_token` (CC = 43), o método mais complexo do projeto, que trata todos os tokens de
  formatação em uma única cadeia de decisões.
- **`DateTimeParser`** – LCOM1 = 24 e LCOM2 = 0,839, mas LCOM4 = 1: todos os métodos estão ligados
  por atributos ou chamadas (o LCOM1 penaliza pares desconexos que, na prática, pertencem ao mesmo
  fluxo). A complexidade também se concentra: `_parse_token` (28), `parse_iso` (22) e
  `_build_datetime` (20).
- **`Locale`** – LCOM1 = 128, LCOM2 = 0,920 e LCOM4 = 9. É uma classe-base com muitos acessores
  independentes (nomes de meses/dias, meridianos, ordinal) e métodos de formatação; o baixo
  compartilhamento é esperado nesse tipo de classe de dados. O CBO = 0 mostra que ela é
  autocontida. As 84 subclasses são quase só dados (CBO = 1, pela herança) e não têm LCOM
  significativo.
- **`TzinfoParser`** – tem um único método, então LCOM não se aplica; `parse` tem CC = 8 e a
  classe depende de 6 unidades (exceções do parser, tipos de `datetime` e `re`).

## 6. Métodos com maior complexidade ciclomática

| # | Classe | Método | CC | Faixa (radon) |
|---:|---|---|---:|---|
| 1 | `DateTimeFormatter` | `_format_token` | 43 | F (crítica) |
| 2 | `Arrow` | `humanize` | 40 | E (crítica) |
| 3 | `ArrowFactory` | `get` | 28 | D (muito complexa) |
| 4 | `DateTimeParser` | `_parse_token` | 28 | D (muito complexa) |
| 5 | `DateTimeParser` | `parse_iso` | 22 | D (muito complexa) |
| 6 | `DateTimeParser` | `_build_datetime` | 20 | C (complexa) |
| 7 | `Arrow` | `dehumanize` | 17 | C (complexa) |
| 8 | `Arrow` | `span` | 12 | C (complexa) |

Os demais métodos com CC entre 6 e 10 (17 métodos) e todos os 146 valores individuais estão em
`metricas_metodos.csv`.

## 7. Interpretação e limitações

- **Não há correlação automática entre cobertura e complexidade.** Na Etapa 3 a suíte atingiu
  100 % de branches; ainda assim, `_format_token` (CC 43) e `humanize` (CC 40) continuam sendo os
  pontos de maior risco de manutenção. Cobertura diz que os caminhos foram executados; CC diz
  quantos caminhos existem.
- **LCOM1 não é comparável entre classes de tamanhos diferentes** (cresce com o quadrado do número
  de métodos). Por isso o relatório traz LCOM2 (normalizado) e LCOM4 (componentes conexos); a
  conclusão de baixa coesão de `Arrow` se sustenta nas três variantes.
- **LCOM e CBO são estáticos.** Atributos herdados não entram no LCOM da subclasse; o CBO não
  detecta acoplamento dinâmico (por exemplo, o encaminhamento via `Arrow.__getattr__`) e conta
  referências apenas de tipo (anotações) como acoplamento.
- **Adaptação ao Python:** atributos de classe e módulos foram tratados como atributos/unidades de
  acoplamento, pois é assim que o código organiza estado e dependências. As definições estão
  implementadas e comentadas em `metricas_projeto.py`.
- **CC do radon:** operadores booleanos e compreensões contam como decisões, então os valores podem
  ser maiores que uma contagem “ingênua” de `if`s; é a definição de McCabe usada pela ferramenta.
- **Sobrecargas excluídas:** `ArrowFactory.get` tem 4 stubs `@overload` e `Arrow.__sub__` tem 2;
  contá-los inflaria artificialmente o número de métodos e o LCOM. Apenas o corpo concreto de cada
  método foi analisado.
- **Versão analisada:** código da versão **1.4.0** (commit `2c1f518`); as métricas são estáticas
  (AST), portanto independentes do interpretador usado.

---

# Etapa 5 – Leitura qualitativa dos testes

Leitura de uma amostra de **18 métodos de teste** do projeto `arrow`, com descrição do que cada um
verifica, contagem de asserções, avaliação dos princípios **FIRST** e classificação dos dublês
segundo **Meszaros**.

## 1. Critério e composição da amostra

**População:** 669 métodos de teste (1.865 casos coletados, por causa das parametrizações), em 7
arquivos. A amostra tem **18 métodos (2,7 % da população)** e foi escolhida por
**estratificação intencional**, não por sorteio:

1. **Todos os arquivos de teste** estão representados.
2. **Todos os níveis da Etapa 2** estão representados: unidade, integração e sistema.
3. **Técnicas relevantes** foram cobertas: teste puro, `pytest.raises`, `parametrize`, fixture de
   classe, laço sobre locales, teste de regressão e uso de dublês.
4. **Fatores de risco** foram incluídos de propósito: relógio real, banco de fusos, dados de
   locale e acoplamento a detalhes de implementação.

| Arquivo | Métodos na amostra | Níveis | Técnicas cobertas |
|---|---:|---|---|
| `test_util.py` | 2 | unidade | funções puras, exceções, `time.time()` |
| `test_formatter.py` | 1 | integração | `parametrize` com 599 fusos |
| `test_parser.py` | 5 | unidade / integração | stub, mock, cache, `parametrize` de fusos, parser+formatter, regressão |
| `test_factory.py` | 2 | sistema | locale real, ISO, relógio real, regressão |
| `test_arrow.py` | 3 | unidade / integração | granularidade, laço de 131 locales, DST/fusos |
| `test_locales.py` | 3 | unidade / sistema | fixture de locale, mock, varredura global |
| `test_api.py` | 2 | unidade / integração | stub, subclasse real |

A amostra **não permite inferência estatística** sobre a suíte; ela foi montada para cobrir a
variedade de técnicas e riscos. Os 18 métodos executam **1.214 casos** (1.198 deles vindos de duas
parametrizações de 599 fusos) e passaram em cerca de **2 s** quando executados isoladamente — o
tempo absoluto varia com a máquina, por isso não é usado como evidência.

## 2. Convenção de contagem de asserções

- Cada `assert` conta como **1 asserção**.
- Cada bloco `pytest.raises(...)` conta como **1 verificação** (a exceção esperada é o oráculo).
- `mock.assert_called_once_with(...)` conta como **1 asserção de interação**, pois verifica
  comportamento.
- Chamadas a helpers de asserção contam as asserções que eles executam; por exemplo,
  `assert_datetime_equality` faz 1 `assert` no caminho em que os `tzinfo` são iguais.
- Em `parametrize` e laços, a coluna **executadas** multiplica pelo número de casos/iterações.

## 3. Fichas dos testes

| # | Teste (arquivo:linha) | Nível | O que verifica | Asserções (estáticas / executadas) | Dublês |
|---:|---|---|---|---:|---|
| 1 | `TestUtil.test_next_weekday` (`test_util.py:10`) | Unidade | O próximo dia da semana após 1970-01-01 para cada valor de 0 a 6; rejeita 7 e -1 com `ValueError`. | 9 (7 `assert` + 2 `raises`) | Nenhum |
| 2 | `TestUtil.test_is_timestamp` (`test_util.py:39`) | Unidade | Aceita inteiro, float e string numérica como timestamp; rejeita `True`/`False`, objeto arbitrário e string ISO. | 8 | Nenhum |
| 3 | `TestFormatterFormatToken.test_timezone_formatter` (`test_formatter.py:130`) | Integração | Para cada um dos 599 fusos, formata `ZZZ` na data fixa 1986-02-14 e compara com `dt.tzname()`; como `ZZZ` também retorna `dt.tzname()`, o oráculo repete a implementação. | 1 / 599 | Nenhum (banco real de fusos) |
| 4 | `TestDateTimeParser.test_parse_multiformat` (`test_parser.py:24`) | Unidade | `_parse_multiformat` tenta o primeiro formato (que lança `ParserError`) e retorna o resultado do segundo. | 2 (1 `assert` + 1 `raises`) | Stub em `DateTimeParser.parse`; objeto de retorno stub |
| 5 | `TestDateTimeParser.test_parser_1_line_caching` (`test_parser.py:99`) | Unidade | Com `cache_size=1`, 100 chamadas ao mesmo formato geram 1 chamada real; alternar formatos gera 2 e depois 3; confere os argumentos. | 6 (300 chamadas ao mock) | Mock em `_generate_pattern_re` |
| 6 | `TestDateTimeParserParse.test_parse_tz_name_zzz` (`test_parser.py:326`) | Integração | Para cada um dos 599 fusos, faz o parse de `"2013-01-01 <fuso>"` com `ZZZ`; rejeita três strings de offset que não são nomes de fuso. | 4 / 2.396 (1 `assert` + 3 `raises` por fuso) | Nenhum (banco real de fusos) |
| 7 | `TestDateTimeParserParse.test_parse_ddd_and_dddd_then_format` (`test_parser.py:645`) | Integração | Faz o parse de dias abreviados e completos e formata de volta para os 7 dias; regressão da issue #446 (parser → formatter). | 14 | Nenhum |
| 8 | `TestFuzzInput.test_no_match_group` (`test_parser.py:1594`) | Unidade | Entrada de formato malformada deve lançar `ParserMatchError`, e não um erro interno de regex; regressão da issue #860. | 1 (`raises`) | Nenhum |
| 9 | `TestGet.test_one_arg_iso_str` (`test_factory.py:206`) | Sistema | `factory.get(dt.isoformat())` reconstrói o `datetime` atual em UTC; compara com tolerância de 10 s. | 1 indireta (helper) | Nenhum (relógio real) |
| 10 | `TestGet.test_locale` (`test_factory.py:356`) | Sistema | Com locale `ja`, `"2010"`/`"YYYY"` vira 2010-01-01 UTC; com locale `de`, uma data completa vira 2019-09-09 UTC; regressão da issue #701. | 2 | Nenhum (locale real) |
| 11 | `TestArrowHumanize.test_granularity` (`test_arrow.py:1944`) | Integração | Humanização de diferenças fixas em segundos/minutos/horas/dias/semanas/meses/trimestres/anos, nas duas direções e com `granularity` escalar ou lista; rejeita unidade inválida. | 60 (59 `assert` + 1 `raises`) | Nenhum |
| 12 | `TestArrowDehumanize.test_now` (`test_arrow.py:2609`) | Integração | Para 131 locales, humaniza ±1 segundo e faz `dehumanize` de volta, comparando com o `Arrow` original. | 2 / 262 (2 por locale) | Nenhum (locales reais) |
| 13 | `TestArrowShift.test_shift_positive_imaginary` (`test_arrow.py:818`) | Unidade (fronteira com tzdata) | `shift` positivo ao atravessar horários inexistentes de DST em Nova York, Paris, Camberra, Kiev e Apia. | 5 | Nenhum (fusos reais) |
| 14 | `TestEnglishLocale.test_describe` (`test_locales.py:110`) | Unidade | Locale inglês descreve `"now"` com e sem `only_distance`, produzindo `"instantly"` e `"just now"`. | 2 | Nenhum (fixture carrega locale real) |
| 15 | `TestModule.test_get_locale_by_class_name` (`test_locales.py:73`) | Unidade | Nome ausente lança `ValueError`; com `globals` substituído, retorna a instância da classe e a instancia exatamente uma vez. | 3 (1 `raises` + 1 `assert` + 1 asserção de interação) | Stub em `globals`; mock/stub na classe de locale; stub na instância |
| 16 | `TestLocaleValidation.test_locale_validation` (`test_locales.py:10`) | Sistema | Para todas as 189 entradas do mapa de locales, valida 15 invariantes: tamanhos de listas de dias/meses, espaçador vazio, entradas não vazias, `names`, `past` e `future`. | 15 / 2.835 (15 × 189) | Nenhum |
| 17 | `TestModule.test_get` (`test_api.py:5`) | Unidade | `arrow.api.get()` delega para `_factory.get` e devolve o valor produzido por ele. | 1 | Stub em `_factory.get` |
| 18 | `TestModule.test_factory` (`test_api.py:20`) | Integração | `arrow.api.factory(SubclasseDeArrow)` devolve um `ArrowFactory` e `utcnow()` produz a subclasse informada. | 2 | Nenhum (subclasse real, não é dublê) |

## 4. Avaliação FIRST

Legenda: **Sim** = atende; **Ressalva** = atende com ressalva; **Não verificável** = não é possível
verificar pelo repositório.

| # | F | I | R | S | T | Observação |
|---:|---|---|---|---|---|---|
| 1 | Sim | Sim | Sim | Sim | Não verificável | Puro e determinístico. |
| 2 | Sim | Sim | Sim | Sim | Não verificável | Usa `time.time()`, mas a asserção é invariante ao valor. |
| 3 | Sim | Sim | Sim | Sim | Não verificável | Oráculo tautológico: esperado e implementação usam `dt.tzname()`. |
| 4 | Sim | Sim | Sim | Sim | Não verificável | Dublês isolam o parser. |
| 5 | Sim | Sim | Sim | Sim | Não verificável | Cache testado com contadores de chamada. |
| 6 | Sim | Sim | Sim | Sim | Não verificável | Esperado e resultado usam o mesmo `ZoneInfo` do banco real. |
| 7 | Sim | Sim | Sim | Sim | Não verificável | Regressão #446; parser e formatter reais. |
| 8 | Sim | Sim | Sim | Sim | Não verificável | Regressão #860; entrada fixa. |
| 9 | Sim | Sim | Ressalva | Sim | Não verificável | Relógio real; tolerância de 10 s reduz o risco. |
| 10 | Sim | Sim | Sim | Sim | Não verificável | Regressão #701; dados de locale no repositório. |
| 11 | Sim | Sim | Sim | Sim | Não verificável | 59 asserções; ver ressalva de granularidade abaixo. |
| 12 | Sim | Sim | Sim | Sim | Não verificável | 131 locales; dados estáticos. |
| 13 | Sim | Sim | Ressalva | Sim | Não verificável | Regras históricas de DST dependem do `tzdata`. |
| 14 | Sim | Sim | Sim | Sim | Não verificável | Locale inglês é dado fixo do projeto. |
| 15 | Sim | Sim | Sim | Sim | Não verificável | Uso clássico de mock para verificar interação. |
| 16 | Sim | Sim | Sim | Sim | Não verificável | Dados estáticos; porém falha pouco diagnóstica. |
| 17 | Sim | Sim | Sim | Sim | Não verificável | Fachada isolada com stub. |
| 18 | Sim | Sim | Sim | Sim | Não verificável | Subclasse real; não há dependência externa. |

### 4.1 F – Fast

Todos os 18 métodos são rápidos: a amostra inteira, com **1.214 casos**, executou em cerca de
**2 s**. Mesmo os dois testes parametrizados sobre 599 fusos não comprometem a velocidade da suíte
completa (43,76 s na Etapa 3).

### 4.2 I – Isolated / Independent

Todos atendem. As fixtures de classe (`time_2013_*`, `arrow_factory`, `lang_locale`, `dt_parser`)
compartilham objetos, mas os testes só leem esses objetos ou criam instâncias locais; não há
dependência de ordem. Os `mocker.patch` são desfeitos automaticamente pelo `pytest-mock`, e o
teste de cache reatribui `self.parser` apenas na instância do teste.

### 4.3 R – Repeatable

**Critério aplicado:** um teste é repetível quando produz o mesmo resultado em qualquer execução,
máquina e momento, sem depender de estado externo mutável. **Ressalva** não significa que o teste
não pôde ser executado: os dois casos abaixo rodaram e passaram. Significa que a garantia de
repetibilidade não vem do desenho do teste, e sim de o código estar correto no ambiente atual.

- **#9 — a entrada não é fixa.**

  ```python
  dt = datetime.now(timezone.utc)
  assert_datetime_equality(self.factory.get(dt.isoformat()), dt)
  ```

  A referência é o próprio `dt` que entrou, então a diferença esperada é zero; o problema é que a
  **entrada muda a cada execução**. Um defeito restrito a certos valores (um microssegundo
  específico, uma data de fronteira) pode passar em uma rodada e falhar em outra, porque o caso
  exercitado é escolhido pelo relógio. Além disso, a tolerância de 10 s de
  `assert_datetime_equality` aceitaria um erro de até 9 s sem falhar — o oráculo é mais fraco que
  uma igualdade exata.

- **#13 — o esperado depende de dado externo versionado.**

  ```python
  new_york = arrow.Arrow(2017, 3, 12, 1, 30, tzinfo="America/New_York")
  assert new_york.shift(hours=+1) == arrow.Arrow(2017, 3, 12, 3, 30, tzinfo="America/New_York")
  ```

  A entrada é fixa, mas o valor esperado (`03:30`) só vale se o banco de fusos disser que Nova
  York pulou de 02:00 para 03:00 naquele dia. Esse banco é dado externo e versionado
  (IANA/tzdata): se a versão do ambiente alterar uma regra histórica, o mesmo código produz outro
  resultado. O projeto declara `tzdata` **sem versão fixada** em `requirements/requirements.txt`,
  o que enfraquece a repetibilidade entre ambientes.

#### Verificação experimental das duas ressalvas

As duas foram medidas; nenhum código foi alterado.

| Verificação | Método | Resultado |
|---|---|---|
| #9 e #13 são estáveis na prática | 20 execuções seguidas dos dois testes | 20/20 aprovados, 0 falhas |
| #9 não depende do fuso da máquina | `TZ` = UTC, Asia/Tokyo, America/Sao_Paulo, Europe/Lisbon | 4/4 aprovados |
| #9 aceita igualdade exata | 2.000 instantes aleatórios com microssegundos, `arrow.get(dt.isoformat()) == dt` | 0 divergências |
| #13 depende do banco de fusos? | offsets das 5 zonas/datas com o banco do sistema (2025b) e com o pacote pip (2026.6) | idênticos nos 5 casos |

```bash
for i in $(seq 1 20); do ../.venv/bin/python -m pytest -q -o addopts="" --no-cov \
  tests/test_factory.py::TestGet::test_one_arg_iso_str \
  tests/test_arrow.py::TestArrowShift::test_shift_positive_imaginary; done
```

**Leitura:** a ressalva do #9 é de **desenho** — entrada não fixada mais tolerância — e a correção
seria de uma linha: comparar com o `dt` capturado em vez de usar o helper com tolerância. A do #13
é de **dado externo**: hoje não se materializa (os dois bancos concordam nos cinco casos), mas só
um pin de versão no ambiente de teste a elimina por completo. Nenhuma das duas foi aplicada: as
marcas **Ressalva** descrevem o código 1.4.0 analisado, e continuam válidas.

Os testes #3 e #6 usam 599 fusos reais, mas o valor esperado é derivado do mesmo `ZoneInfo` usado
pelo código; a lista é filtrada para zonas disponíveis em `zoneinfo`, então a repetibilidade é
boa, ainda que dependa da presença das zonas no ambiente. Os demais testes são determinísticos:
datas fixas, dados de locale versionados no repositório e dublês.

### 4.4 S – Self-validating

Todos têm oráculo automático: `assert`, `pytest.raises` ou asserção de interação
(`assert_called_once_with`). Nenhum teste da amostra depende de inspeção manual.

### 4.5 T – Timely

**Não é possível verificar pelo repositório** quando cada teste foi escrito em relação ao código.
Por isso a coluna está como **Não verificável**. Há evidência de manutenção oportuna em três regressões:
**#7** (issue #446), **#8** (issue #860) e **#10** (issue #701), cujos comentários indicam que o
teste foi criado para cobrir um defeito já conhecido. Isso é qualidade de regressão, mas não prova
prática test-first.

## 5. Uso de dublês (Meszaros)

Classificação segundo o **papel no teste**, não pelo tipo de objeto criado: `mocker.Mock()` pode
funcionar como stub ou como mock dependendo de o teste verificar, ou não, as interações.

| Teste | Objeto dublê | Classificação | Justificativa |
|---|---|---|---|
| #4 `test_parse_multiformat` | `DateTimeParser.parse` (dois patches) | **Stub** | O primeiro fornece `side_effect=ParserError`; o segundo, `return_value=mock_datetime`. O teste só usa os valores produzidos, sem verificar chamadas. |
| #4 `test_parse_multiformat` | `mock_datetime` | **Stub** | Objeto de retorno pré-programado, usado como sentinela na igualdade; não tem comportamento próprio. |
| #5 `test_parser_1_line_caching` | `DateTimeParser._generate_pattern_re` | **Mock** | O teste verifica `call_count` e `call_args_list`, isto é, o comportamento de interação. |
| #15 `test_get_locale_by_class_name` | `locales.globals` | **Stub** | Substituído por uma função que devolve um dicionário fixo; nenhuma chamada é verificada. |
| #15 `test_get_locale_by_class_name` | `mock_locale_cls` | **Mock + stub** | É um mock porque `assert_called_once_with()` verifica a instanciação; é também stub porque `return_value` fornece a instância usada pelo código. |
| #15 `test_get_locale_by_class_name` | `mock_locale_obj` | **Stub** | Instância devolvida e comparada por igualdade; não se verifica comportamento dela. |
| #17 `test_get` | `arrow.api._factory.get` | **Stub** | Retorna `"result"` fixo; o teste verifica apenas o valor repassado, não a chamada. |

**Não há dummy nem fake na amostra.** Um dummy seria um objeto passado apenas para preencher
parâmetro e nunca usado; um fake seria uma implementação simplificada com comportamento real. A
subclasse `MockCustomArrowClass` do teste #18 **não é um fake**: é uma subclasse real de `Arrow`,
herdando o comportamento verdadeiro, usada para verificar se a fábrica respeita o parâmetro
`type`.

### 5.1 Testes sem dublês e dependências externas

Quatorze dos 18 testes não usam dublês. Eles lidam com dependências externas usando **objetos
reais e dados versionados**:

- **Banco de fusos:** #3, #6 e #13 usam `zoneinfo`/`tzdata` reais (599 zonas nos testes
  parametrizados). Não há mock de fuso, o que dá confiança à integração; #13 é o único que
  compara tempos de parede fixos em transições históricas e, por isso, depende mais diretamente
  da versão do banco.
- **Locales:** #10, #12, #14, #16 usam o registro e as classes de locale reais do projeto; os
  dados fazem parte do repositório.
- **Relógio:** #9 usa `datetime.now(timezone.utc)`; #2 usa `time.time()`. Não há injeção de
  relógio.
- **Rede, banco de dados e arquivos:** nenhum teste da amostra usa esses recursos.

## 6. Síntese qualitativa

**Pontos fortes**

- A maioria da amostra respeita F, I e S; os testes são rápidos e têm oráculos claros.
- O uso de dublês é **cirúrgico**: apenas 4 dos 18 testes usam dublês, e eles isolam exatamente a
  fronteira que precisa ser controlada (parser, cache, registro de locales, fachada da API).
- Há testes de regressão com número de issue, o que ajuda a rastrear por que o caso existe.
- Os testes de integração usam dados reais (fusos e locales), cobrindo comportamento que mocks
  não revelariam.

**Pontos de atenção**

- **Repetibilidade (R):** #9 usa o relógio real como entrada e aceita 10 s de tolerância; #13
  depende de regras históricas de `tzdata` sem versão fixada. A verificação em 4.3 mostra que
  ambas passaram em 20/20 execuções, mas a garantia não vem do desenho do teste; para
  reprodutibilidade estrita, convém fixar a versão do banco no ambiente de teste e trocar a
  asserção do #9 por igualdade exata.
- **Oráculo fraco:** o teste #3 compara `_format_token(dt, "ZZZ")` com `dt.tzname()`, mas a
  própria implementação de `ZZZ` é `return dt.tzname()`. O teste detecta mudanças de
  implementação, porém não valida se a abreviação retornada está correta; ele apenas confirma que
  o caminho chega ao `tzname()`.
- **Testes muito largos:** #11 (59 asserções), #12 (262 execuções) e #16 (2.835 execuções)
  concentram muitos comportamentos em um único método. Se a primeira asserção falhar, as demais
  não executam, e o diagnóstico fica menos preciso. Parametrizar ou dividir por comportamento
  melhoraria a localização da falha.
- **Mensagens de falha:** #16 não inclui o nome do locale na mensagem; em uma falha, é preciso
  investigar qual entrada e qual invariante quebrou. O mesmo vale para #12, cuja asserção não
  mostra o `lang` corrente.
- **Redundância:** #16 percorre as **189 entradas** de `_locale_map`, mas existem apenas **85
  classes** de locale; aliases fazem a mesma classe ser validada várias vezes.
- **Acoplamento a detalhes:** #15 substitui `locales.globals`, um detalhe de implementação; é
  aceitável em teste unitário, mas torna o teste sensível a refatorações internas. #4 configura
  atributos `string`/`fmt` no mock que não são usados nas asserções, o que adiciona ruído.
- **T (Timely):** não auditável pelo código; a suíte é madura, mas não se pode afirmar prática test-first.

### Recomendações

1. Fixar `tzdata` no ambiente de testes e registrar a versão usada nas medições.
2. Parametrizar os testes largos por locale/faixa e incluir o locale na mensagem da asserção.
3. Em #16, iterar sobre `set(self.locales.values())` para evitar validações duplicadas.
4. Substituir o relógio real de #9 por um instante fixo injetado, se o projeto quiser
   repetibilidade independente do relógio.
5. Remover do mock de #4 os atributos `string`/`fmt` que não participam da verificação.
6. Em #3, usar um valor esperado independente (por exemplo, abreviação fixa para um conjunto
   pequeno de fusos) em vez de comparar a saída com a mesma expressão que a implementa.

## 7. Como reproduzir a amostra

```bash
cd arrow
../.venv/bin/python -m pytest -q -p no:cacheprovider --no-cov \
  tests/test_util.py::TestUtil::test_next_weekday \
  tests/test_util.py::TestUtil::test_is_timestamp \
  tests/test_formatter.py::TestFormatterFormatToken::test_timezone_formatter \
  tests/test_parser.py::TestDateTimeParser::test_parse_multiformat \
  tests/test_parser.py::TestDateTimeParser::test_parser_1_line_caching \
  tests/test_parser.py::TestDateTimeParserParse::test_parse_tz_name_zzz \
  tests/test_parser.py::TestDateTimeParserParse::test_parse_ddd_and_dddd_then_format \
  tests/test_parser.py::TestFuzzInput::test_no_match_group \
  tests/test_factory.py::TestGet::test_one_arg_iso_str \
  tests/test_factory.py::TestGet::test_locale \
  tests/test_arrow.py::TestArrowHumanize::test_granularity \
  tests/test_arrow.py::TestArrowDehumanize::test_now \
  tests/test_arrow.py::TestArrowShift::test_shift_positive_imaginary \
  tests/test_locales.py::TestEnglishLocale::test_describe \
  tests/test_locales.py::TestModule::test_get_locale_by_class_name \
  tests/test_locales.py::TestLocaleValidation::test_locale_validation \
  tests/test_api.py::TestModule::test_get \
  tests/test_api.py::TestModule::test_factory
```

Resultado observado: **1.214 passed em cerca de 2 s**. O `--no-cov` é necessário porque o
`--cov-fail-under=99` do `tox.ini` é intencionalmente incompatível com a execução de um
subconjunto: sem ele, o pytest reportaria cobertura abaixo do limite e retornaria código de falha
de cobertura, embora todos os testes tenham passado. Para a medição de cobertura, deve-se rodar a
suíte completa (Etapa 3).

---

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

### Reconciliação com o plano de trabalho

A divisão de tarefas do grupo
(`divisao_de_tarefas_trabalho_arrow.pdf`, Etapa 6, Integrante 1) indicava `Arrow.humanize`. A unidade
efetivamente analisada é `Arrow.now()`/`Arrow.utcnow()`, mas o acoplamento temporal apontado no
plano continua coberto: `humanize` também lê o relógio diretamente quando `other` não é informado
(`arrow/arrow.py:1164-1166`):

```python
if other is None:
    utc = dt_datetime.now(timezone.utc).replace(tzinfo=timezone.utc)
    dt = utc.astimezone(self._datetime.tzinfo)
```

A diferença de escopo é justificada por onde a dependência está concentrada:

- em `humanize`, a leitura do relógio ocorre em **um único ramo** (o `other is None`); o restante
do método opera sobre `self._datetime` e sobre o argumento `other`, que os testes já podem fixar;
- em `now`/`utcnow`, a leitura do relógio **é** o método inteiro, e é dela que
  `ArrowFactory.now()`/`utcnow()` e os testes de sistema herdam a tolerância de 10 s.

Por isso o seam foi proposto onde a dependência é total. Com o relógio injetável, `humanize` passa
a poder usar o mesmo mecanismo (`Arrow.now(clock=...)`/`utcnow(clock=...)`) em vez da chamada
direta, o que estende o ganho sem introduzir um segundo mecanismo de injeção.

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
- `humanize` (`arrow/arrow.py:1165`) mantém a chamada direta a `dt_datetime.now(timezone.utc)`;
  trocá-la pelo relógio injetado é o passo seguinte natural, mas fica fora desta proposta para não
  alterar de novo a assinatura de um método que já é testado por outro ângulo.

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
> preserva a API pública existente e pode ser aplicada de forma incremental. A Etapa 7 implementa
> os testes determinísticos **sem** aplicar a refatoração, substituindo apenas o relógio dentro do
> teste — o que confirma experimentalmente o diagnóstico desta etapa.

---

# Etapa 7 – Contribuição com novos testes

## 1. Unidade escolhida

**Unidade:** `Arrow.now()` e `Arrow.utcnow()`, incluindo as delegações de `ArrowFactory`
(`arrow/arrow.py:182-233` e `arrow/factory.py:299-340`).

**Justificativa:** é a mesma unidade diagnosticada na Etapa 6. Os testes existentes comparam o
resultado com o relógio real usando tolerância de 10 s (`tests/utils.py:assert_datetime_equality`),
então **não distinguem o instante correto de um instante errado por até 10 segundos**. Esse é o
vazio de teste que os novos casos preenchem.

### Por que não os métodos sugeridos na divisão de tarefas

A divisão de tarefas citava `Arrow.dehumanize`, `TzinfoParser.parse`, `Arrow.ceil/floor` e
`util.validate_ordinal` como candidatos “mal cobertos”. A medição da Etapa 3 mostra que eles já
estão com **100 % de linhas e 100 % de branches**: o critério “método mal coberto” não se aplica
mais a este projeto. O que resta de fraco não é cobertura, é **força de asserção**, e o caso com
oráculo por tolerância é o exemplo mais claro e verificável. As duas únicas linhas descobertas
(`arrow/parser.py:28-29`) são o fallback de `zoneinfo` para Python < 3.9 e não podem ser cobertas
na versão testada (3.12.3).

## 2. Técnica

Nenhuma alteração no código de produção. `arrow/arrow.py` faz
`from datetime import datetime as dt_datetime`, ou seja, `dt_datetime` é um **alias de classe no
topo do módulo**; substituí-lo temporariamente controla só o relógio lido pelo Arrow, sem patch
global em `datetime`.

```python
class FixedDatetime(datetime):
    fixed = datetime(1970, 1, 1, tzinfo=timezone.utc)

    @classmethod
    def now(cls, tz=None):
        if tz is None:
            return cls.fixed.replace(tzinfo=None)
        return cls.fixed.astimezone(tz)


@pytest.fixture
def fixed_clock(monkeypatch):
    def install(value):
        FixedDatetime.fixed = value
        monkeypatch.setattr(arrow_module, "dt_datetime", FixedDatetime)

    return install
```

A subclasse é um `datetime` de verdade, então `Arrow.__init__` continua construindo objetos
válidos; o `monkeypatch` garante a restauração ao fim de cada teste.

## 3. Casos adicionados

Arquivo `tests/test_arrow_clock.py` (classe `TestArrowClock`, 8 testes, sem tolerância):

| # | Teste | O que afirma |
|---:|---|---|
| 1 | `test_utcnow_returns_exact_instant` | instante exato, **microssegundos inclusive**, e `fold == 0` |
| 2 | `test_now_with_zoneinfo_returns_exact_instant` | `now(ZoneInfo("Asia/Tokyo"))` converte o instante fixo para +09:00 |
| 3 | `test_now_with_pytz_returns_exact_instant` | mesmo resultado com `pytz`, cobrindo o ramo `localize` do `__init__` |
| 4 | `test_now_without_timezone_uses_local_zone` | o instante convertido para UTC é exatamente o fixo, e o `utcoffset` é o do fuso local |
| 5 | `test_now_preserves_fold` | horário ambíguo (`2021-11-07 01:30 America/New_York`) devolve `fold == 1` e offset de inverno (-05:00) |
| 6 | `test_factory_utcnow_returns_exact_instant` | `arrow.utcnow()` devolve o instante fixo |
| 7 | `test_factory_now_with_string_returns_exact_instant` | `arrow.now("Asia/Tokyo")` resolve o fuso e devolve o instante exato |
| 8 | `test_factory_now_without_timezone_uses_local_zone` | `arrow.now()` sem fuso mantém o instante convertido para UTC |

O caso 5 é o único que depende de uma linha de `fold` preservado: a comparação entre `datetime`
conscientes do mesmo fuso ignora `fold`, por isso a asserção verifica `result.fold` e o `utcoffset`
separadamente, e não apenas a igualdade.

## 4. Resultados medidos

| Métrica | Antes (1.865 testes) | Depois (1.873 testes) |
|---|---:|---:|
| Testes aprovados | 1.865 | **1.873** |
| Falhas / erros | 0 / 0 | **0 / 0** |
| C0 (linhas) | 2.313 / 2.315 (99,91 %) | **2.313 / 2.315 (99,91 %)** |
| C1 (branches) | 692 / 692 (100 %) | **692 / 692 (100 %)** |
| Cobertura combinada | 99,93 % | **99,93 %** |
| `--cov-fail-under=99` | atingido | **atingido** |

**A cobertura não sobe** — e isso está registrado de propósito. As linhas de `now`/`utcnow` já eram
executadas pelos testes existentes; o ganho é de **qualidade da asserção**, não de porcentagem. Um relatório que apresentasse “cobertura de 99,91 % para 100 %” aqui estaria medindo
outra coisa.

### Demonstração da diferença

O script `scripts/etapa7_demonstracao.py` injeta um relógio **9 segundos adiantado** e avalia as
duas formas de asserção. Saída registrada em `analise/etapa7-demonstracao.txt`:

```
Instante verdadeiro:        2026-12-10T22:14:20+00:00
Relógio injetado:           2026-12-10T22:14:29+00:00 (+9 s)
Arrow.utcnow() retornou:    2026-12-10T22:14:29+00:00
Desvio em relação ao real:  9.000 s

Asserção atual (|desvio| < 10 s):  PASSA
Asserção nova (igualdade exata):   FALHA
```

Com 9 s de erro o teste atual continua verde; o teste novo o detecta. É a evidência objetiva do que
a Etapa 6 argumenta.

## 5. Defeitos encontrados

**Nenhum.** Os oito casos passaram sem ajuste de asserção, e o comportamento em horário ambíguo
(`fold = 1`) mostrou-se correto. Não houve, portanto, defeito a reportar; a contribuição é de
proteção contra regressão, não de correção.

## 6. Limitações

- **Cobertura estática:** não há linha nova a cobrir; o ganho é de força de asserção (seção 4).
- **Escopo do patch:** a substituição de `arrow.arrow.dt_datetime` vale para o módulo inteiro
durante o teste. Qualquer `isinstance(x, dt_datetime)` executado nesse escopo veria a subclasse;
os oito casos não exercitam esses caminhos.
- **Acoplamento ao alias interno:** os testes dependem do nome `dt_datetime` em `arrow.arrow`. Se
o projeto trocar a forma de importar `datetime`, os testes quebram — o que também sinaliza que a
refatoração da Etapa 6 é o caminho definitivo.
- **`now()` sem fuso:** o valor de parede continua dependendo do fuso da máquina; o que fica
determinístico é o instante convertido para UTC (casos 4 e 8).
- **`Arrow.humanize`:** a chamada direta a `dt_datetime.now` (linha 1165) permanece; ver Etapa 6,
seção 5.

## 7. Entregáveis e reprodução

```bash
cd arrow
git apply ../testes-novos/etapa7.patch
COVERAGE_FILE=../analise/.coverage-etapa7 ../.venv/bin/python -m pytest -v -o addopts="" \
    --cov-branch --cov=arrow --cov-fail-under=99 --cov-report=term-missing \
    --cov-report=json:../analise/etapa7-coverage.json 2>&1 | tee ../analise/etapa7-suite.log
```

| Arquivo | Conteúdo |
|---|---|
| `testes-novos/test_arrow_clock.py` | os 8 testes, no padrão da suíte |
| `testes-novos/etapa7.patch` | patch de 105 linhas, aplicável sobre a tag `1.4.0` |
| `analise/etapa7-suite.log` | execução completa depois (1.873 testes) |
| `analise/etapa7-coverage.json`, `analise/.coverage-etapa7` | cobertura depois (JSON e base do coverage.py) |
| `analise/etapa7-demonstracao.txt` | saída do experimento de tolerância |
| `scripts/etapa7_demonstracao.py` | script que reproduz o experimento |

O patch foi gerado com `git add -N` + `git diff` (sem commit) e verificado com `git apply --check`;
o clone permanece limpo no commit `2c1f518`.

---

# Reprodutibilidade

Todos os números deste relatório podem ser reexecutados a partir do código fixado em `arrow/`
(versão 1.4.0, commit `2c1f518`).

| Etapa | Comando | Artefatos |
|---|---|---|
| 2 | `.venv/bin/python scripts/inventario_testes.py` e `.venv/bin/python scripts/classificar_testes.py` | `analise/inventario-testes.csv` (669 testes com nível e justificativa) |
| 3 | Execução descrita na seção 2 da Etapa 3 | `analise/suite.log`, `resultados.xml`, `cobertura.xml`, `coverage.json`, `analise/.coverage` |
| 3 | `.venv/bin/python scripts/cobertura_classe.py` | `analise/cobertura-classes.csv` (93 classes, C0 por classe) |
| 4 | `cd analise && ../.venv/bin/python ../scripts/metricas_projeto.py --src ../arrow/arrow --csv metricas_classes.csv --metodos metricas_metodos.csv` | `analise/metricas_classes.csv` (93 classes), `analise/metricas_metodos.csv` (146 métodos), `analise/metricas_resumo.json` |
| 7 | `cd arrow && git apply ../testes-novos/etapa7.patch` e a suíte da seção 7 da Etapa 7 | `analise/etapa7-suite.log`, `analise/etapa7-coverage.json` |
| 7 | `.venv/bin/python scripts/etapa7_demonstracao.py` | `analise/etapa7-demonstracao.txt` |
| todas | `.venv/bin/python scripts/relatorio_pdf.py` (requer `weasyprint` e `markdown`) | `RELATORIO_CONSOLIDADO.pdf` (35 páginas, gerado deste `.md`) |
| todas | `.venv/bin/python scripts/ambiente.py` | `analise/ambiente.txt` |

O `ambiente.txt` registra interpretador, commit e estado do clone, versões dos pacotes e o
SHA-256 de cada arquivo-fonte analisado, permitindo conferir que os artefatos vieram exatamente do
código declarado.
