import argparse
import hashlib
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REPO_ARROW = BASE_DIR / "arrow"


def saida_git(*args: str) -> str:
    try:
        resultado = subprocess.run(
            ["git", *args],
            cwd=REPO_ARROW,
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError) as erro:
        return f"indisponível ({erro})"
    return resultado.stdout.strip() or "(vazio)"


def sha256(caminho: Path) -> str:
    digest = hashlib.sha256()
    with caminho.open("rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            digest.update(bloco)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Registra o ambiente de execução e a versão do código analisado."
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=BASE_DIR / "analise" / "ambiente.txt",
        help="Arquivo de saída (padrão: analise/ambiente.txt)",
    )
    args = parser.parse_args()

    linhas = [
        "Ambiente de execução — Raio-X do Projeto Arrow",
        f"Gerado em (UTC): {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "[Interpretador]",
        f"Python: {sys.version.replace(chr(10), ' ')}",
        f"Executável: {sys.executable}",
        f"Implementação: {platform.python_implementation()}",
        f"Plataforma: {platform.platform()}",
        "",
        "[Código analisado]",
        f"Diretório: {REPO_ARROW}",
        f"Commit: {saida_git('rev-parse', 'HEAD')}",
        f"Tag: {saida_git('describe', '--tags', '--always')}",
        f"Alterações pendentes: {saida_git('status', '--short')}",
        "",
        "[Pacotes instalados]",
    ]

    from importlib.metadata import distributions

    pacotes = sorted(
        (dist.metadata["Name"] or "", dist.version) for dist in distributions()
    )
    linhas.extend(f"{nome}=={versao}" for nome, versao in pacotes if nome)

    linhas.extend(["", "[SHA-256 dos arquivos analisados]"])
    arquivos = sorted((REPO_ARROW / "arrow").glob("*.py")) + sorted(
        (REPO_ARROW / "tests").glob("*.py")
    )
    for arquivo in arquivos:
        linhas.append(f"{sha256(arquivo)}  {arquivo.relative_to(REPO_ARROW).as_posix()}")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"Ambiente registrado em: {args.out}")


if __name__ == "__main__":
    main()
