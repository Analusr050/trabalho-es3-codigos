# Raio-X do Projeto Arrow — Trabalho Prático de Testes

Análise de testes da biblioteca Python [`arrow`](https://github.com/arrow-py/arrow) (datas e horários)
para o trabalho prático da disciplina ES3.

## Versão fixada

Todo o trabalho é feito sobre a versão **1.4.0** do Arrow, no commit
`2c1f5185ad66bf3b1cf8c0812f4b4fe65ac46656` (tag `1.4.0`). A cópia do código-fonte em `arrow/`
está nesse commit, e os números do relatório (contagem de testes, cobertura e métricas) valem para
ele — não para a branch `master`, que tem 39 testes de locale a mais.

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `arrow/` | Código-fonte do Arrow 1.4.0 (clone do repositório oficial, fixado no commit acima) |
| `scripts/inventario_testes.py` | Inventaria as funções de teste via AST (arquivo, classe, método, linha) |
| `scripts/classificar_testes.py` | Preenche nível e justificativa de cada teste na pirâmide |
| `scripts/cobertura_classe.py` | Extrai a cobertura C0 por classe a partir dos dados do coverage.py |
| `scripts/ambiente.py` | Registra interpretador, commit, pacotes e SHA-256 dos arquivos analisados |
| `scripts/metricas_projeto.py` | Métricas de projeto (LCOM1/LCOM2/LCOM4, CBO e CC via radon), copiado do repositório do grupo sem alterações |
| `scripts/etapa7_demonstracao.py` | Injeta um relógio 9 s adiantado e compara a asserção por tolerância com a de igualdade exata |
| `scripts/relatorio_pdf.py` | Converte `RELATORIO_CONSOLIDADO.md` em PDF (Markdown → HTML → WeasyPrint) |
| `analise/inventario-testes.csv` | 669 funções de teste com nível e justificativa |
| `analise/suite.log` | Saída completa da suíte (um teste por linha) |
| `analise/resultados.xml` | Resultados no formato JUnit |
| `analise/cobertura.xml`, `analise/coverage.json`, `analise/.coverage` | Cobertura C0/C1 (Cobertura, JSON e base do coverage.py) |
| `analise/cobertura-classes.csv` | C0 por classe (93 classes) |
| `analise/metricas_classes.csv` | LCOM/CBO/CC por classe (93 classes) |
| `analise/metricas_metodos.csv` | CC individual dos 146 métodos |
| `analise/metricas_resumo.json` | Resumo das métricas por classe em JSON |
| `analise/etapa7-suite.log`, `analise/etapa7-coverage.json` | Suíte e cobertura depois dos testes novos (1.873 testes) |
| `analise/etapa7-demonstracao.txt` | Saída do experimento de tolerância |
| `analise/ambiente.txt` | Ambiente de execução e hashes do código medido |
| `relatorio/` | Relatórios das etapas |
| `slides/` | Apresentação final |
| `testes-novos/` | `test_arrow_clock.py` (8 testes determinísticos) e `etapa7.patch` (aplicável sobre 1.4.0) |

## Ambiente e reprodução

Requisito do projeto: Python ≥ 3.8. A execução registrada em `analise/` usou Python 3.12.3 e
pytest 9.2.0.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e "arrow[test]"
python3 scripts/ambiente.py
```

Suíte com cobertura (gera todos os relatórios em `analise/`, sem sujar o clone do Arrow):

```bash
cd arrow
COVERAGE_FILE=../analise/.coverage ../.venv/bin/python -m pytest -v \
    -o addopts="" --cov-branch --cov=arrow --cov-fail-under=99 \
    --cov-report=term-missing \
    --cov-report=xml:../analise/cobertura.xml \
    --cov-report=json:../analise/coverage.json \
    -o junit_family=legacy --junitxml=../analise/resultados.xml 2>&1 \
    | tee ../analise/suite.log
```

Resultado obtido: **1865 passed**, C0 99,91 % (2313/2315 comandos), C1 100 % (692/692 branches),
cobertura combinada 99,93 %. As duas únicas linhas não cobertas são `arrow/parser.py:28-29`
(fallback de `zoneinfo` para Python < 3.9).

Pirâmide de testes:

```bash
python3 scripts/inventario_testes.py
python3 scripts/classificar_testes.py
```

Cobertura por classe:

```bash
python3 scripts/cobertura_classe.py
```

Métricas de projeto (Etapa 4):

```bash
.venv/bin/python -m pip install radon
cd analise
../.venv/bin/python ../scripts/metricas_projeto.py \
    --src ../arrow/arrow \
    --csv metricas_classes.csv \
    --metodos metricas_metodos.csv
```

O script grava `metricas_resumo.json` no diretório corrente, por isso a execução parte de
`analise/`. Resultado: 93 classes, 146 métodos, CC total 561 (média 3,84; máxima 43 em
`DateTimeFormatter._format_token`).

Testes novos (Etapa 7) — determinísticos para `Arrow.now()`/`utcnow()`, sem alterar o código de
produção:

```bash
cd arrow
git apply ../testes-novos/etapa7.patch
COVERAGE_FILE=../analise/.coverage-etapa7 ../.venv/bin/python -m pytest -v -o addopts="" \
    --cov-branch --cov=arrow --cov-fail-under=99 --cov-report=term-missing \
    --cov-report=json:../analise/etapa7-coverage.json 2>&1 \
    | tee ../analise/etapa7-suite.log
```

Resultado: **1.873 passed** (8 novos), cobertura inalterada (2.313/2.315 linhas, 692/692 branches).
O ganho é de força de asserção: `.venv/bin/python scripts/etapa7_demonstracao.py` mostra que
um relógio 9 s adiantado passa pela asserção antiga (tolerância de 10 s) e falha na nova.

Relatório em PDF (requer `pip install weasyprint markdown pygments`):

```bash
.venv/bin/python scripts/relatorio_pdf.py
```

Gera `arrow_arquivos/RELATORIO_CONSOLIDADO.pdf` (35 páginas) a partir do `.md`, com sumário e
quebra de página por etapa.

## Pirâmide de testes (669 métodos)

| Arquivo | Unidade | Integração | Sistema | Total |
|---|---:|---:|---:|---:|
| `tests/test_api.py` | 3 | 1 | 0 | 4 |
| `tests/test_arrow.py` | 165 | 60 | 0 | 225 |
| `tests/test_factory.py` | 0 | 0 | 49 | 49 |
| `tests/test_formatter.py` | 25 | 1 | 0 | 26 |
| `tests/test_locales.py` | 231 | 1 | 3 | 235 |
| `tests/test_parser.py` | 119 | 6 | 0 | 125 |
| `tests/test_util.py` | 5 | 0 | 0 | 5 |
| **Total** | **548 (81,9 %)** | **69 (10,3 %)** | **52 (7,8 %)** | **669** |
