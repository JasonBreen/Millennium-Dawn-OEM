"""Check the startup country groups against the live game tree."""

import pytest
from shared.paths import REPO_ROOT
from validate_countries import STARTUP_COUNTRY_GROUPS, country_group_drift


@pytest.mark.parametrize(("array", "trigger"), STARTUP_COUNTRY_GROUPS)
def test_country_group_matches_startup_array(array, trigger):
    finding = country_group_drift(REPO_ROOT, array, trigger)
    assert finding is None, finding
