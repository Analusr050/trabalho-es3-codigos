from datetime import datetime, timezone

import pytest
import pytz

import arrow
from arrow import arrow as arrow_module

try:
    from zoneinfo import ZoneInfo
except ImportError:
    from backports.zoneinfo import ZoneInfo


class FixedDatetime(datetime):
    fixed = datetime(1970, 1, 1, tzinfo=timezone.utc)

    @classmethod
    def now(cls, tz=None):
        if tz is None:
            return cls.fixed.replace(tzinfo=None)
        return cls.fixed.astimezone(tz)


@pytest.fixture
def fixed_clock(monkeypatch):
    def install(value):
        FixedDatetime.fixed = value
        monkeypatch.setattr(arrow_module, "dt_datetime", FixedDatetime)

    return install


class TestArrowClock:
    def test_utcnow_returns_exact_instant(self, fixed_clock):
        instant = datetime(2021, 11, 7, 1, 30, 0, 123456, tzinfo=timezone.utc)
        fixed_clock(instant)

        result = arrow.Arrow.utcnow()

        assert result._datetime == instant
        assert result.fold == 0

    def test_now_with_zoneinfo_returns_exact_instant(self, fixed_clock):
        fixed_clock(datetime(2021, 11, 7, 1, 30, 0, 123456, tzinfo=timezone.utc))

        result = arrow.Arrow.now(ZoneInfo("Asia/Tokyo"))

        assert result._datetime == datetime(
            2021, 11, 7, 10, 30, 0, 123456, tzinfo=ZoneInfo("Asia/Tokyo")
        )

    def test_now_with_pytz_returns_exact_instant(self, fixed_clock):
        fixed_clock(datetime(2021, 11, 7, 1, 30, 0, 123456, tzinfo=timezone.utc))

        result = arrow.Arrow.now(pytz.timezone("Asia/Tokyo"))

        assert result._datetime == datetime(
            2021, 11, 7, 10, 30, 0, 123456, tzinfo=ZoneInfo("Asia/Tokyo")
        )

    def test_now_without_timezone_uses_local_zone(self, fixed_clock):
        instant = datetime(2021, 6, 15, 12, 0, 0, tzinfo=timezone.utc)
        fixed_clock(instant)

        result = arrow.Arrow.now()

        assert result._datetime.astimezone(timezone.utc) == instant
        assert result.utcoffset() == instant.astimezone().utcoffset()

    def test_now_preserves_fold(self, fixed_clock):
        new_york = ZoneInfo("America/New_York")
        ambiguous = datetime(2021, 11, 7, 1, 30, 0, tzinfo=new_york, fold=1)
        fixed_clock(ambiguous)

        result = arrow.Arrow.now(new_york)

        assert result.fold == 1
        assert result.utcoffset() == ambiguous.utcoffset()

    def test_factory_utcnow_returns_exact_instant(self, fixed_clock):
        instant = datetime(2021, 11, 7, 1, 30, 0, 123456, tzinfo=timezone.utc)
        fixed_clock(instant)

        result = arrow.utcnow()

        assert result._datetime == instant

    def test_factory_now_with_string_returns_exact_instant(self, fixed_clock):
        fixed_clock(datetime(2021, 11, 7, 1, 30, 0, 123456, tzinfo=timezone.utc))

        result = arrow.now("Asia/Tokyo")

        assert result._datetime == datetime(
            2021, 11, 7, 10, 30, 0, 123456, tzinfo=ZoneInfo("Asia/Tokyo")
        )

    def test_factory_now_without_timezone_uses_local_zone(self, fixed_clock):
        instant = datetime(2021, 6, 15, 12, 0, 0, tzinfo=timezone.utc)
        fixed_clock(instant)

        result = arrow.now()

        assert result._datetime.astimezone(timezone.utc) == instant
        assert result.utcoffset() == instant.astimezone().utcoffset()
