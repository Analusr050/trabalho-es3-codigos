import argparse
import ast
import csv
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def extrair_testes_arquivo(caminho_arquivo: Path, raiz_repo: Path) -> list[dict]:
    codigo = caminho_arquivo.read_text(encoding="utf-8")
    arvore = ast.parse(codigo, filename=str(caminho_arquivo))
    arquivo_rel = caminho_arquivo.relative_to(raiz_repo).as_posix()

    registros = []

    for node in arvore.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            params = [arg.arg for arg in node.args.args if arg.arg not in ("self", "cls")]
            registros.append({
                "arquivo": arquivo_rel,
                "classe": "-",
                "metodo": node.name,
                "linha": node.lineno,
                "parametros": ", ".join(params),
                "nivel": "",
                "justificativa": "",
            })

        elif isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name.startswith("test_"):
                    params = [arg.arg for arg in item.args.args if arg.arg not in ("self", "cls")]
                    registros.append({
                        "arquivo": arquivo_rel,
                        "classe": node.name,
                        "metodo": item.name,
                        "linha": item.lineno,
                        "parametros": ", ".join(params),
                        "nivel": "",
                        "justificativa": "",
                    })

    return registros


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Inventaria as funções de teste (arquivo, classe, método) via AST."
    )
    parser.add_argument(
        "--tests",
        type=Path,
        default=BASE_DIR / "arrow" / "tests",
        help="Caminho para o diretório tests/ do Arrow (padrão: trabalho-es3/arrow/tests)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=BASE_DIR / "analise" / "inventario-testes.csv",
        help="Caminho do CSV de saída (padrão: trabalho-es3/analise/inventario-testes.csv)",
    )
    args = parser.parse_args()

    dir_tests = args.tests.resolve()
    if not dir_tests.is_dir():
        raise SystemExit(f"Erro: diretório de testes não encontrado em {dir_tests}")

    raiz_repo = dir_tests.parent
    arquivos_teste = sorted(dir_tests.glob("test_*.py"))
    todos_registros = []
    contagem_por_arquivo = Counter()

    for arquivo in arquivos_teste:
        encontrados = extrair_testes_arquivo(arquivo, raiz_repo)
        todos_registros.extend(encontrados)
        contagem_por_arquivo[arquivo.name] = len(encontrados)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    campos = ["arquivo", "classe", "metodo", "linha", "parametros", "nivel", "justificativa"]

    with args.out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=campos)
        writer.writeheader()
        writer.writerows(todos_registros)

    print("Resumo do Inventário de Testes (Arrow 1.4.0)")
    for nome_arq, qtd in sorted(contagem_por_arquivo.items(), key=lambda x: (-x[1], x[0])):
        print(f"  {nome_arq:<20} {qtd:>4} testes")
    print("-" * 36)
    print(f"  {'TOTAL':<20} {len(todos_registros):>4} testes")
    print(f"\nArquivo gerado em: {args.out}")


if __name__ == "__main__":
    main()