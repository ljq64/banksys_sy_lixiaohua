"""Placeholder tests to verify pytest is wired correctly."""

import sys
from pathlib import Path
from unittest.mock import patch

# Ensure project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


def test_app_module_imports():
    """Verify core modules can be imported."""
    import app  # noqa: F401
    import ml_model  # noqa: F401


def test_main_page_loads():
    """Verify the Streamlit main page renders without error."""
    from app.main import main

    assert callable(main)

    with (
        patch("streamlit.set_page_config"),
        patch("streamlit.title"),
        patch("streamlit.markdown"),
        patch("streamlit.info"),
        patch("streamlit.success"),
    ):
        main()
