# Etapa 3 – Cobertura de testes (C0 e C1)

Medição da cobertura de **comandos (C0)** e de **branches/decisões (C1)** do projeto **arrow**,
executada sobre a suíte completa em `tests/`.

## 1. Ferramenta e configuração

- **Ferramenta:** [`pytest-cov`](https://pytest-cov.readthedocs.io/) (plugin do pytest para o
  [`coverage.py`](https://coverage.readthedocs.io/)).
- **Configuração já existente no projeto** (`tox.ini`, seção `[pytest]`):

  ```ini
  addopts = -v --cov-branch --cov=arrow --cov-fail-under=99 \
            --cov-report=term-missing --cov-report=xml --junitxml=junit.xml
  ```

  Ou seja, o projeto já roda em modo **branch** (`--cov-branch`), mede apenas o pacote `arrow`
  (`--cov=arrow`) e **falha o build se a cobertura total ficar abaixo de 99 %**
  (`--cov-fail-under=99`). O CI (`.github/workflows/continuous_integration.yml`) envia
  `coverage.xml` ao Codecov.

- **Ambiente usado:** Python 3.14.10, `arrow 1.4.0`, `pytest 9.2.0`, em um virtualenv local
  (`.venv`, já ignorado pelo `.gitignore`).

## 2. Como reproduzir

```bash
cd arrow
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements/requirements-tests.txt .
.venv/bin/python -m pytest \
    --cov-report=term-missing \
    --cov-report=json:coverage.json \
    --cov-report=html:htmlcov
```

O comando usa automaticamente o `addopts` do `tox.ini`; os relatórios são gerados em
`coverage.xml` (XML/Codecov), `coverage.json` (dados brutos), `htmlcov/` (HTML navegável) e
`junit.xml` (resultados). O termo exibe a tabela com as colunas `Stmts`, `Miss`, `Branch` e
`BrPart`.

## 3. Resultado da execução

| Métrica | Resultado |
|---|---|
| Testes executados | **1902 passed** (0 failed, 0 skipped) |
| Tempo | 5,89 s |
| Avisos | 1 (`DeprecationWarning` de `dateutil.zoneinfo` em `tests/utils.py`) |
| Cobertura de comandos (**C0**) | **99,91 %** (2288 de 2290 comandos) |
| Cobertura de branches (**C1**) | **100,00 %** (692 de 692 branches) |
| Cobertura combinada (coverage.py) | **99,93 %** |
| Limite mínimo configurado | 99 % — **atingido** |

### C0 × C1

- **C0 (comandos/instruções):** `(2288 / 2290) × 100 = 99,91 %`. Apenas 2 comandos nunca foram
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
| `arrow/arrow.py` | 560 | 0 | 100,00 % | 240 | 0 | 100,00 % |
| `arrow/constants.py` | 12 | 0 | 100,00 % | 0 | 0 | 100,00 % |
| `arrow/factory.py` | 79 | 0 | 100,00 % | 50 | 0 | 100,00 % |
| `arrow/formatter.py` | 100 | 0 | 100,00 % | 70 | 0 | 100,00 % |
| `arrow/locales.py` | 1172 | 0 | 100,00 % | 176 | 0 | 100,00 % |
| `arrow/parser.py` | 294 | 2 | 99,32 % | 134 | 0 | 100,00 % |
| `arrow/util.py` | 45 | 0 | 100,00 % | 22 | 0 | 100,00 % |
| **TOTAL** | **2290** | **2** | **99,91 %** | **692** | **0** | **100,00 %** |

## 5. Comandos não cobertos

A única lacuna de C0 está em `arrow/parser.py`, linhas **28–29**:

```python
try:
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
except ImportError:
    from backports.zoneinfo import ZoneInfo, ZoneInfoNotFoundError  # linhas 28-29
```

**Motivo:** é o *fallback* para Python < 3.9, quando `zoneinfo` ainda não fazia parte da biblioteca
padrão. No Python 3.14 usado na medição, o `import` da linha 27 sempre funciona, então o `except`
nunca é executado. O trecho é legítimo e necessário: o projeto declara suporte a Python ≥ 3.8
(`requires-python = ">=3.8"` e `envlist` do tox com `py38`), e em Python 3.8 essas linhas seriam
cobertas. Não é, portanto, código morto nem uma falha de teste.

Além disso, o relatório contabiliza **159 linhas excluídas** (`excluded_lines`) por decisão de
configuração/`# pragma: no cover`: sobrecargas de tipagem (`@overload` com corpo `...`) em
`api.py` e blocos defensivos específicos de plataforma em `arrow.py`/`constants.py`. Essas linhas
não entram no denominador de C0/C1.

## 6. Leitura dos resultados

- **C0 de 99,91 %** mostra que praticamente todo o código de produção é executado pela suíte.
- **C1 de 100 %** é o resultado mais forte: não há decisão com apenas um dos caminhos testados,
  o que reduz o risco de defeitos em casos de borda (`if`/`else`, `try`/`except`, laços).
- O projeto já **impõe 99 %** como porta de qualidade no `tox.ini`; a execução passou com folga.
- **Limitação:** cobertura alta não mede a qualidade das asserções — um teste pode executar a linha
  sem verificar o resultado. A Etapa 2 (pirâmide) e a revisão dos testes complementam essa leitura.
- **Limitação ambiental:** a medição foi feita apenas em Python 3.14. Nos demais interpretadores do
  `envlist` (3.8–3.13), os números podem variar pontualmente por causa de ramos específicos de
  versão (como o `fallback` de `zoneinfo`); o CI do projeto executa a matriz completa.
