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

Legenda: ✅ atende · ⚠️ atende com ressalva · n/v não observável a partir do código.

| # | F | I | R | S | T | Observação |
|---:|---|---|---|---|---|---|
| 1 | ✅ | ✅ | ✅ | ✅ | n/v | Puro e determinístico. |
| 2 | ✅ | ✅ | ✅ | ✅ | n/v | Usa `time.time()`, mas a asserção é invariante ao valor. |
| 3 | ✅ | ✅ | ✅ | ✅ | n/v | Oráculo tautológico: esperado e implementação usam `dt.tzname()`. |
| 4 | ✅ | ✅ | ✅ | ✅ | n/v | Dublês isolam o parser. |
| 5 | ✅ | ✅ | ✅ | ✅ | n/v | Cache testado com contadores de chamada. |
| 6 | ✅ | ✅ | ✅ | ✅ | n/v | Esperado e resultado usam o mesmo `ZoneInfo` do banco real. |
| 7 | ✅ | ✅ | ✅ | ✅ | n/v | Regressão #446; parser e formatter reais. |
| 8 | ✅ | ✅ | ✅ | ✅ | n/v | Regressão #860; entrada fixa. |
| 9 | ✅ | ✅ | ⚠️ | ✅ | n/v | Relógio real; tolerância de 10 s reduz o risco. |
| 10 | ✅ | ✅ | ✅ | ✅ | n/v | Regressão #701; dados de locale no repositório. |
| 11 | ✅ | ✅ | ✅ | ✅ | n/v | 59 asserções; ver ressalva de granularidade abaixo. |
| 12 | ✅ | ✅ | ✅ | ✅ | n/v | 131 locales; dados estáticos. |
| 13 | ✅ | ✅ | ⚠️ | ✅ | n/v | Regras históricas de DST dependem do `tzdata`. |
| 14 | ✅ | ✅ | ✅ | ✅ | n/v | Locale inglês é dado fixo do projeto. |
| 15 | ✅ | ✅ | ✅ | ✅ | n/v | Uso clássico de mock para verificar interação. |
| 16 | ✅ | ✅ | ✅ | ✅ | n/v | Dados estáticos; porém falha pouco diagnóstica. |
| 17 | ✅ | ✅ | ✅ | ✅ | n/v | Fachada isolada com stub. |
| 18 | ✅ | ✅ | ✅ | ✅ | n/v | Subclasse real; não há dependência externa. |

### 4.1 F – Fast

Todos os 18 métodos são rápidos: a amostra inteira, com **1.214 casos**, executou em cerca de
**2 s**. Mesmo os dois testes parametrizados sobre 599 fusos não
comprometem a velocidade da suíte completa (5,89 s na Etapa 3).

### 4.2 I – Isolated / Independent

Todos atendem. As fixtures de classe (`time_2013_*`, `arrow_factory`, `lang_locale`, `dt_parser`)
compartilham objetos, mas os testes só leem esses objetos ou criam instâncias locais; não há
dependência de ordem. Os `mocker.patch` são desfeitos automaticamente pelo `pytest-mock`, e o
teste de cache reatribui `self.parser` apenas na instância do teste.

### 4.3 R – Repeatable

Dois testes têm repetibilidade **condicionada ao ambiente**:

- **#9:** usa `datetime.now(timezone.utc)` e aceita diferença de até 10 s; é repetível na prática,
  mas depende do relógio da máquina.
- **#13:** usa regras históricas de DST de cinco fusos; se o `tzdata` mudar regras passadas, o
  resultado pode divergir. O projeto inclui `tzdata`, mas **sem versão fixada** em
  `requirements/requirements.txt`, o que enfraquece a repetibilidade estrita.

Os testes #3 e #6 usam 599 fusos reais, mas o valor esperado é derivado do mesmo `ZoneInfo` usado
pelo código; a lista é filtrada para zonas disponíveis em `zoneinfo`, então a repetibilidade é
boa, ainda que dependa da presença das zonas no ambiente. Os demais testes são determinísticos:
datas fixas, dados de locale versionados no repositório e dublês.

### 4.4 S – Self-validating

Todos têm oráculo automático: `assert`, `pytest.raises` ou asserção de interação
(`assert_called_once_with`). Nenhum teste da amostra depende de inspeção manual.

### 4.5 T – Timely

**Não é possível verificar pelo repositório** quando cada teste foi escrito em relação ao código.
Por isso a coluna está como `n/v`. Há evidência de manutenção oportuna em três regressões:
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

- **Repetibilidade (R):** o teste #13 depende de regras históricas de `tzdata` sem versão fixada;
  para reprodutibilidade estrita, convém fixar a versão no ambiente de teste ou documentar a
  versão usada no relatório.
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
.venv/bin/python -m pytest -q -p no:cacheprovider --no-cov \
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
