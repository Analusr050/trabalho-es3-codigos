import sys
from datetime import datetime, timedelta, timezone

import arrow
from arrow import arrow as arrow_module


class SkewedDatetime(datetime):
    fixed = datetime(1970, 1, 1, tzinfo=timezone.utc)

    @classmethod
    def now(cls, tz=None):
        if tz is None:
            return cls.fixed.replace(tzinfo=None)
        return cls.fixed.astimezone(tz)


def main() -> int:
    true_instant = datetime.now(timezone.utc).replace(microsecond=0)
    SkewedDatetime.fixed = true_instant + timedelta(seconds=9)

    original = arrow_module.dt_datetime
    arrow_module.dt_datetime = SkewedDatetime
    try:
        result = arrow.Arrow.utcnow()
    finally:
        arrow_module.dt_datetime = original

    deviation = abs((result._datetime - true_instant).total_seconds())
    old_assertion = deviation < 10
    new_assertion = result._datetime == true_instant

    print("Demonstração da Etapa 7 — asserção por tolerância x igualdade exata")
    print(f"Instante verdadeiro:        {true_instant.isoformat()}")
    print(f"Relógio injetado:           {SkewedDatetime.fixed.isoformat()} (+9 s)")
    print(f"Arrow.utcnow() retornou:    {result._datetime.isoformat()}")
    print(f"Desvio em relação ao real:  {deviation:.3f} s")
    print("")
    print(f"Asserção atual (|desvio| < 10 s):  {'PASSA' if old_assertion else 'FALHA'}")
    print(f"Asserção nova (igualdade exata):   {'PASSA' if new_assertion else 'FALHA'}")
    print("")
    print("Conclusão: com 9 s de erro o teste atual continua verde; o teste novo o detecta.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
