"""Opt-in GET-only runtime check; never sends /chat or changes profile."""
import os
import pytest
import stand


@pytest.mark.skipif(os.environ.get("HW13_RUNTIME_PREFLIGHT") != "1", reason="explicit runtime preflight only")
def test_stand_readonly_preflight():
    assert isinstance(stand.health(), dict)
    assert isinstance(stand.profile(), dict)
    assert stand.prompt_version()
