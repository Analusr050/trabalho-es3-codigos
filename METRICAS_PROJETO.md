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

O analisador está em `metricas_projeto.py` e usa apenas a biblioteca padrão + `radon`:

```bash
cd arrow
.venv/bin/python -m pip install radon
.venv/bin/python metricas_projeto.py
```

Saídas geradas:

| Arquivo | Conteúdo |
|---|---|
| `metricas_classes.csv` | 93 classes com LCOM1/LCOM2/LCOM4, CBO, CC total/média/máxima, método mais complexo e lista de acoplamentos |
| `metricas_metodos.csv` | 146 métodos com a CC individual |
| `metricas_resumo.json` | versão JSON do resumo por classe |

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
- **Versão analisada:** código da tag `1.4.0` (commit `2c1f518`); as métricas são estáticas
  (AST), portanto independentes do interpretador usado.
