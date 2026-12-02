"""Fork-specific test configuration.

This fork replaces upstream's gemini_tts with its own implementation (speed via
ffmpeg atempo, Bac/Nam accent style prompts, pause-based timeline, retries).
Upstream tests that assert upstream's Gemini behaviour are skipped here.
"""
import pytest

_FORK_GEMINI_DIVERGENCE = (
    "test_gemini_empty_audio.py",
    "test_voice.py::TestVoiceService::test_gemini_tts_uses_google_genai_and_compatible_submaker_fields",
    "test_voice.py::TestVoiceService::test_tts_strips_gemini_style_metadata_before_dispatch",
    "test_voice_rate_unsupported.py::test_gemini_logs_that_a_requested_speed_is_ignored",
    "gemini:Zephyr-Bright-gemini_tts-Gemini TTS",
)


def pytest_collection_modifyitems(items):
    skip = pytest.mark.skip(reason="fork uses a custom gemini_tts (see test/conftest.py)")
    for item in items:
        if any(key in item.nodeid for key in _FORK_GEMINI_DIVERGENCE):
            item.add_marker(skip)
