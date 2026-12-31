"""Small deterministic utility contracts used by render/update loops."""

from pyvisualiser.core.framecore import Cache, Smoother


def test_cache_returns_inserted_value_and_none_for_missing_key():
    cache = Cache(maxitems=3)
    cache.add("spectrum", [1, 2, 3])

    assert cache.find("spectrum") == [1, 2, 3]
    assert cache.find("missing") is None


def test_cache_evicts_oldest_entry_when_capacity_is_exceeded():
    cache = Cache(maxitems=2)
    cache.add("first", 1)
    cache.add("second", 2)
    cache.add("third", 3)

    assert cache.find("first") is None
    assert cache.find("second") == 2
    assert cache.find("third") == 3


def test_smoother_output_is_bounded_by_configured_maximum():
    smoother = Smoother(maximum=1.0, ave_size=5)
    for value in (0.2, 0.4, 0.6, 0.8, 1.2, 0.9):
        smoother.add(value)

    result = smoother.smoothed()
    assert 0.0 <= result <= 1.0


def test_smoother_starts_at_zero():
    smoother = Smoother(maximum=10.0, ave_size=5)
    assert smoother.smoothed() == 0.0
