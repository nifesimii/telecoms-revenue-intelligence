"""Configuration contract tests."""

from backend.config import _resolve_payment_source


def test_atlas_render_preview_always_matches_local_simulated_source():
    assert _resolve_payment_source("apdp", "atlas") == "simulated"
    assert _resolve_payment_source("simulated", "atlas") == "simulated"


def test_pre_rename_service_name_is_still_forced_to_simulated():
    assert _resolve_payment_source("apdp", "fbb-preview") == "simulated"


def test_separate_integration_environment_can_enable_apdp():
    assert _resolve_payment_source("apdp", "fbb-apdp-integration") == "apdp"


def test_unknown_payment_source_fails_safe_to_simulated():
    assert _resolve_payment_source("unknown", "") == "simulated"
