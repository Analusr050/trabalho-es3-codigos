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

**Versão de referência:** tag `1.4.0` (commit `2c1f518`). Uma versão anterior deste documento
trazia 708 métodos; a diferença de 39 vinha de testes de locale que existem apenas na branch
`master`, posterior à 1.4.0.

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
