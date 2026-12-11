import argparse
import csv
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

JUSTIFICATIVA_LOCALE = (
    "Testa um único locale isoladamente "
    "(describe, _format_timeframe, _format_relative, plurais, meses e dias)."
)

CLASSES = {
    ("tests/test_api.py", "TestModule"): (
        "Unidade",
        "Verifica a delegação da fachada api para _factory com mocker.patch; colaborador substituído por dublê.",
    ),
    ("tests/test_arrow.py", "TestTestArrowInit"): (
        "Unidade",
        "Valida a construção de Arrow com parâmetros padrão e datas de referência.",
    ),
    ("tests/test_arrow.py", "TestTestArrowFactory"): (
        "Unidade",
        "Fábricas de classe (now, utcnow, fromtimestamp, fromdatetime, ...) de um único componente.",
    ),
    ("tests/test_arrow.py", "TestTestArrowRepresentation"): (
        "Unidade",
        "repr, str, hash, format e clone do objeto.",
    ),
    ("tests/test_arrow.py", "TestArrowAttribute"): (
        "Unidade",
        "Propriedades (week, quarter, fold, ambiguous, ...).",
    ),
    ("tests/test_arrow.py", "TestArrowComparison"): (
        "Unidade",
        "Operadores de comparação entre objetos Arrow.",
    ),
    ("tests/test_arrow.py", "TestArrowMath"): (
        "Unidade",
        "Operações + e - com timedelta, datetime e Arrow.",
    ),
    ("tests/test_arrow.py", "TestArrowDatetimeInterface"): (
        "Unidade",
        "Delegação à interface de datetime.",
    ),
    ("tests/test_arrow.py", "TestArrowFalsePositiveDst"): (
        "Unidade",
        "Regressão de DST na construção de Arrow.",
    ),
    ("tests/test_arrow.py", "TestArrowConversion"): (
        "Integração",
        "to() resolvido contra o banco real de fusos em várias zonas e transições de DST.",
    ),
    ("tests/test_arrow.py", "TestArrowPickling"): (
        "Unidade",
        "Serialização e desserialização do objeto (pickle).",
    ),
    ("tests/test_arrow.py", "TestArrowReplace"): (
        "Unidade",
        "Substituição de atributos e validações.",
    ),
    ("tests/test_arrow.py", "TestArrowShift"): (
        "Unidade",
        "Deslocamentos de data/hora, incluindo datetimes imaginários.",
    ),
    ("tests/test_arrow.py", "TestArrowRange"): (
        "Unidade",
        "Geração de intervalos por unidade de tempo.",
    ),
    ("tests/test_arrow.py", "TestArrowSpanRange"): (
        "Unidade",
        "Intervalos e limites (bounds, exact).",
    ),
    ("tests/test_arrow.py", "TestArrowInterval"): ("Unidade", "Método interval()."),
    ("tests/test_arrow.py", "TestArrowSpan"): ("Unidade", "span(), floor() e ceil()."),
    ("tests/test_arrow.py", "TestArrowHumanize"): (
        "Integração",
        "Arrow + subsistema de locales: humanize seleciona e usa o locale.",
    ),
    ("tests/test_arrow.py", "TestArrowHumanizeTestsWithLocale"): (
        "Integração",
        "humanize com locale explícito (ru).",
    ),
    ("tests/test_arrow.py", "TestArrowDehumanize"): (
        "Integração",
        "Ida e volta humanize → dehumanize sobre vários locales.",
    ),
    ("tests/test_arrow.py", "TestArrowIsBetween"): ("Unidade", "Comparação de intervalos."),
    ("tests/test_arrow.py", "TestArrowUtil"): (
        "Unidade",
        "Métodos auxiliares privados (_get_datetime, _get_tzinfo, _get_iteration_params).",
    ),
    ("tests/test_factory.py", "TestGet"): (
        "Sistema",
        "Fluxo público completo: entrada em dezenas de formatos → parser/factory → Arrow.",
    ),
    ("tests/test_factory.py", "TestUtcNow"): (
        "Sistema",
        "Endpoint público factory.utcnow() ponta a ponta.",
    ),
    ("tests/test_factory.py", "TestNow"): (
        "Sistema",
        "Endpoint público factory.now() com e sem fuso.",
    ),
    ("tests/test_formatter.py", "TestFormatterFormatToken"): (
        "Unidade",
        "Tokens de formatação sobre um único componente.",
    ),
    ("tests/test_formatter.py", "TestFormatterBuiltinFormats"): (
        "Unidade",
        "Formatos prontos (ATOM, RFC 822/2822/3339, RSS, W3C, ...) com saída esperada fixa.",
    ),
    ("tests/test_locales.py", "TestModule"): (
        "Unidade",
        "Funções do módulo locales com o mapa de locales substituído por dublês.",
    ),
    ("tests/test_locales.py", "TestCustomLocale"): (
        "Integração",
        "Registro e resolução de um locale customizado no mapa real (Locale + get_locale).",
    ),
    ("tests/test_locales.py", "TestLocaleValidation"): (
        "Sistema",
        "Varre todos os locales e valida a integridade global do catálogo (tamanhos de listas, entradas vazias, nomes duplicados).",
    ),
    ("tests/test_parser.py", "TestDateTimeParser"): (
        "Unidade",
        "_parse_multiformat, _parse_token e cache; colaboradores internos substituídos por mocker.",
    ),
    ("tests/test_parser.py", "TestDateTimeParserParse"): (
        "Unidade",
        "parse() com formatos, tokens, timestamps, arredondamento, pontuação, espaços e erros.",
    ),
    ("tests/test_parser.py", "TestDateTimeParserRegex"): ("Unidade", "Regex de tokens (_FORMAT_RE)."),
    ("tests/test_parser.py", "TestDateTimeParserISO"): ("Unidade", "parse_iso() e variantes ISO."),
    ("tests/test_parser.py", "TestTzinfoParser"): (
        "Integração",
        "Resolução de nomes de fuso contra o banco real de timezones (zoneinfo/dateutil).",
    ),
    ("tests/test_parser.py", "TestDateTimeParserMonthName"): ("Unidade", "Nomes de meses."),
    ("tests/test_parser.py", "TestDateTimeParserMeridians"): ("Unidade", "Indicadores AM/PM."),
    ("tests/test_parser.py", "TestDateTimeParserMonthOrdinalDay"): (
        "Unidade",
        "Dia ordinal do mês (Do).",
    ),
    ("tests/test_parser.py", "TestDateTimeParserSearchDate"): (
        "Unidade",
        "Busca de data em texto livre.",
    ),
    ("tests/test_parser.py", "TestFuzzInput"): (
        "Unidade",
        "Regressões de entradas malformadas que não devem estourar exceções inesperadas.",
    ),
    ("tests/test_util.py", "TestUtil"): (
        "Unidade",
        "next_weekday, is_timestamp, validate_ordinal, normalize_timestamp e iso_to_gregorian: funções puras, sem colaboradores.",
    ),
}

METODOS = {
    ("tests/test_api.py", "TestModule", "test_factory"): (
        "Integração",
        "Constrói um ArrowFactory real e verifica a criação de Arrow customizada: api + factory + Arrow.",
    ),
    ("tests/test_arrow.py", "TestTestArrowInit", "test_init_pytz_timezone"): (
        "Integração",
        "Integração com pytz na construção de Arrow.",
    ),
    ("tests/test_arrow.py", "TestArrowDatetimeInterface", "test_simplejson"): (
        "Integração",
        "Integração com simplejson na serialização.",
    ),
    ("tests/test_formatter.py", "TestFormatterFormatToken", "test_timezone_formatter"): (
        "Integração",
        "Parametrizado sobre todas as zonas de zoneinfo/dateutil: valida a abreviação contra o banco real de fusos.",
    ),
}


def classificar(registro: dict) -> tuple[str, str]:
    chave_metodo = (registro["arquivo"], registro["classe"], registro["metodo"])
    chave_classe = (registro["arquivo"], registro["classe"])
    if chave_metodo in METODOS:
        return METODOS[chave_metodo]
    if chave_classe in CLASSES:
        return CLASSES[chave_classe]
    if registro["arquivo"] == "tests/test_locales.py" and registro["classe"].startswith("Test"):
        return ("Unidade", JUSTIFICATIVA_LOCALE)
    raise SystemExit(f"Erro: sem classificação para {chave_metodo}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Preenche nível e justificativa da pirâmide no inventário de testes."
    )
    parser.add_argument(
        "--inventario",
        type=Path,
        default=BASE_DIR / "analise" / "inventario-testes.csv",
        help="CSV gerado por scripts/inventario_testes.py",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="CSV de saída (padrão: sobrescreve o inventário)",
    )
    args = parser.parse_args()

    origem = args.inventario.resolve()
    destino = (args.out or origem).resolve()
    if not origem.is_file():
        raise SystemExit(f"Erro: inventário não encontrado em {origem}")

    with origem.open(encoding="utf-8", newline="") as f:
        registros = list(csv.DictReader(f))

    for registro in registros:
        registro["nivel"], registro["justificativa"] = classificar(registro)

    campos = ["arquivo", "classe", "metodo", "linha", "parametros", "nivel", "justificativa"]
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=campos)
        writer.writeheader()
        writer.writerows(registros)

    total = Counter(r["nivel"] for r in registros)
    print("Classificação na pirâmide de testes (Arrow 1.4.0)")
    for nivel in ("Unidade", "Integração", "Sistema"):
        percentual = f"{100 * total[nivel] / len(registros):.1f}".replace(".", ",")
        print(f"  {nivel:<12} {total[nivel]:>4}  ({percentual} %)")
    print("-" * 36)
    print(f"  {'TOTAL':<12} {len(registros):>4}")
    print(f"\nArquivo gerado em: {destino}")


if __name__ == "__main__":
    main()
