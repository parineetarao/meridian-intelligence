import pytest

from graph import graph_builder  # noqa: F401
from graph.nodes.orchestrator import FRIENDLY_PAIRS, HOSTILE_PAIRS, apply_pair_limits

# Written out on purpose: a changed or dropped limit must fail here
CAPS = [
    ('ALGERIA', 'MOROCCO', 48.0),
    ('ARMENIA', 'AZERBAIJAN', 30.0),
    ('AUSTRALIA', 'CHINA', 54.0),
    ('AUSTRALIA', 'NORTH KOREA', 36.0),
    ('BELARUS', 'USA', 40.0),
    ('CHINA', 'INDIA', 52.0),
    ('CHINA', 'JAPAN', 50.0),
    ('CHINA', 'PHILIPPINES', 48.0),
    ('CHINA', 'TAIWAN', 36.0),
    ('CHINA', 'USA', 54.0),
    ('COLOMBIA', 'VENEZUELA', 44.0),
    ('CUBA', 'USA', 42.0),
    ('EGYPT', 'ETHIOPIA', 46.0),
    ('FRANCE', 'NORTH KOREA', 36.0),
    ('FRANCE', 'RUSSIA', 38.0),
    ('GERMANY', 'NORTH KOREA', 36.0),
    ('GERMANY', 'RUSSIA', 38.0),
    ('GREECE', 'TURKEY', 60.0),
    ('INDIA', 'PAKISTAN', 35.0),
    ('IRAN', 'ISRAEL', 32.0),
    ('IRAN', 'SAUDI ARABIA', 38.0),
    ('IRAN', 'UK', 40.0),
    ('IRAN', 'USA', 34.0),
    ('ISRAEL', 'SYRIA', 28.0),
    ('JAPAN', 'NORTH KOREA', 34.0),
    ('MYANMAR', 'USA', 42.0),
    ('NORTH KOREA', 'SOUTH KOREA', 28.0),
    ('NORTH KOREA', 'UK', 36.0),
    ('NORTH KOREA', 'USA', 32.0),
    ('POLAND', 'RUSSIA', 40.0),
    ('RUSSIA', 'UK', 38.0),
    ('RUSSIA', 'UKRAINE', 22.0),
    ('RUSSIA', 'USA', 38.0),
    ('SYRIA', 'USA', 32.0),
    ('USA', 'VENEZUELA', 40.0),
]
FLOORS = [
    ('ARGENTINA', 'BRAZIL', 64.0),
    ('AUSTRALIA', 'CANADA', 80.0),
    ('AUSTRALIA', 'INDIA', 70.0),
    ('AUSTRALIA', 'INDONESIA', 66.0),
    ('AUSTRALIA', 'JAPAN', 78.0),
    ('AUSTRALIA', 'NEW ZEALAND', 88.0),
    ('AUSTRALIA', 'USA', 80.0),
    ('AUSTRIA', 'GERMANY', 82.0),
    ('BANGLADESH', 'INDIA', 65.0),
    ('BELGIUM', 'NETHERLANDS', 84.0),
    ('CANADA', 'UK', 82.0),
    ('CANADA', 'USA', 82.0),
    ('CHINA', 'PAKISTAN', 68.0),
    ('CHINA', 'RUSSIA', 62.0),
    ('FINLAND', 'SWEDEN', 86.0),
    ('FRANCE', 'GERMANY', 78.0),
    ('FRANCE', 'INDIA', 68.0),
    ('FRANCE', 'ITALY', 76.0),
    ('FRANCE', 'SPAIN', 76.0),
    ('GERMANY', 'POLAND', 72.0),
    ('INDIA', 'JAPAN', 68.0),
    ('INDIA', 'USA', 65.0),
    ('IRAN', 'RUSSIA', 60.0),
    ('ISRAEL', 'USA', 72.0),
    ('JAPAN', 'SOUTH KOREA', 68.0),
    ('JAPAN', 'USA', 78.0),
    ('NIGERIA', 'SOUTH AFRICA', 58.0),
    ('NORWAY', 'SWEDEN', 88.0),
    ('PHILIPPINES', 'USA', 68.0),
    ('SAUDI ARABIA', 'UAE', 74.0),
    ('SAUDI ARABIA', 'USA', 65.0),
    ('SOUTH KOREA', 'USA', 76.0),
    ('UK', 'USA', 80.0),
    ('USA', 'VIETNAM', 62.0),
]


@pytest.mark.parametrize("a,b,cap", CAPS)
def test_cap(a, b, cap):
    for x, y in ((a, b), (b, a)):
        assert apply_pair_limits(100, x, y) == cap
        assert apply_pair_limits(0, x, y) == 0


@pytest.mark.parametrize("a,b,floor", FLOORS)
def test_floor(a, b, floor):
    for x, y in ((a, b), (b, a)):
        assert apply_pair_limits(0, x, y) == floor
        assert apply_pair_limits(100, x, y) == 100


def test_every_limit_is_covered():
    assert (len(CAPS), len(FLOORS)) == (len(HOSTILE_PAIRS), len(FRIENDLY_PAIRS))


def test_unlisted_pair_is_untouched():
    assert apply_pair_limits(57, "PERU", "KENYA") == 57
