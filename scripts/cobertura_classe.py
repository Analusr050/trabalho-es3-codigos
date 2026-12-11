import argparse
import ast
import csv
from pathlib import Path

import coverage

BASE_DIR = Path(__file__).resolve().parent.parent


def classes_do_arquivo(caminho: Path) -> list[tuple[str, int, int]]:
    arvore = ast.parse(caminho.read_text(encoding="utf-8"), filename=str(caminho))
    encontradas = []
    for node in ast.walk(arvore):
        if isinstance(node, ast.ClassDef):
            encontradas.append((node.name, node.lineno, node.end_lineno or node.lineno))
    return encontradas


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extrai a cobertura C0 por classe do arquivo de dados do coverage.py."
    )
    parser.add_argument(
        "--dados",
        type=Path,
        default=BASE_DIR / "analise" / ".coverage",
        help="Arquivo de dados do coverage (padrão: analise/.coverage)",
    )
    parser.add_argument(
        "--fonte",
        type=Path,
        default=BASE_DIR / "arrow",
        help="Raiz do código-fonte (padrão: arrow/)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=BASE_DIR / "analise" / "cobertura-classes.csv",
        help="CSV de saída (padrão: analise/cobertura-classes.csv)",
    )
    args = parser.parse_args()

    if not args.dados.is_file():
        raise SystemExit(f"Erro: dados do coverage não encontrados em {args.dados}")

    cov = coverage.Coverage(data_file=str(args.dados))
    cov.load()

    registros = []
    for arquivo in sorted(cov.get_data().measured_files()):
        caminho = Path(arquivo)
        if not caminho.is_file():
            continue
        _, statements, _, missing, _ = cov.analysis2(str(caminho))
        statements = set(statements)
        missing = set(missing)
        relativo = caminho.relative_to(args.fonte.resolve()).as_posix()
        for nome, inicio, fim in classes_do_arquivo(caminho):
            linhas = {linha for linha in statements if inicio <= linha <= fim}
            if not linhas:
                continue
            sem_cobertura = len(linhas & missing)
            cobertas = len(linhas) - sem_cobertura
            registros.append({
                "arquivo": relativo,
                "classe": nome,
                "linha_inicial": inicio,
                "linha_final": fim,
                "comandos": len(linhas),
                "cobertos": cobertas,
                "c0_percentual": f"{100 * cobertas / len(linhas):.2f}",
            })

    campos = ["arquivo", "classe", "linha_inicial", "linha_final", "comandos", "cobertos", "c0_percentual"]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=campos)
        writer.writeheader()
        writer.writerows(registros)

    total = sum(r["comandos"] for r in registros)
    cobertos = sum(r["cobertos"] for r in registros)
    print(f"Classes analisadas: {len(registros)}")
    print(f"Comandos em classes: {cobertos}/{total} ({100 * cobertos / total:.2f} %)")
    print(f"Arquivo gerado em: {args.out}")


if __name__ == "__main__":
    main()
