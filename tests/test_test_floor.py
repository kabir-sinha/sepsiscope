"""The test-count floor used by CI (SEPSISCOPE_MIN_TESTS)."""

from __future__ import annotations

import pytest
from conftest import check_test_floor


def test_floor_unset_or_met() -> None:
    check_test_floor(5, None)
    check_test_floor(5, "")
    check_test_floor(5, "5")


def test_floor_not_met_stops_the_run() -> None:
    with pytest.raises(pytest.exit.Exception, match="only 4 tests collected; the floor is 5"):
        check_test_floor(4, "5")
