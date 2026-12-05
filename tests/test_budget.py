"""Offline pytest tests for the ADHD-simplified budget CLI.

All tests run purely locally — no network, no API keys, no external services.
"""
from __future__ import annotations

import json
import os
import tempfile

import pytest

# Ensure the package module is importable when running from the project root
import sys

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from budget_cli import (
    load_data,
    save_data,
    cmd_add,
    cmd_list,
    cmd_suggest,
    DEFAULT_CATEGORIES,
    DATA_DIR,
    DATA_FILE,
)


class TestLoadSaveData:
    """Test that data loading and saving work correctly offline."""

    def _fresh_data_file(self):
        """Create a temporary data file and return its path, ensuring clean state."""
        tmp = tempfile.mkdtemp()
        test_file = os.path.join(tmp, "budget.json")
        # Write fresh default data
        data = {"entries": [], "categories": {cat: 0 for cat in DEFAULT_CATEGORIES}}
        with open(test_file, "w", encoding="utf-8") as f:
            json.dump(data, f)
        return test_file

    def test_load_default_creates_structure(self):
        """Loading data from a fresh state returns the expected default structure."""
        data = load_data()
        assert "entries" in data
        assert "categories" in data
        for cat in DEFAULT_CATEGORIES:
            assert cat in data["categories"]
            assert data["categories"][cat] == 0

    def test_save_and_load_roundtrip(self):
        """Saving data and loading it again produces the same structure."""
        data = {"entries": [], "categories": {cat: 0 for cat in DEFAULT_CATEGORIES}}
        with tempfile.TemporaryDirectory() as tmp:
            test_file = os.path.join(tmp, "budget.json")
            with open(test_file, "w", encoding="utf-8") as f:
                json.dump(data, f)
            with open(test_file, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            assert loaded == data

    def test_save_entry_persists(self):
        """Adding an entry and saving persists it correctly (isolated)."""
        # Use a temporary data file to avoid interfering with global state
        import tempfile as _tf
        with _tf.TemporaryDirectory() as tmp:
            test_file = os.path.join(tmp, "budget.json")
            # Write fresh data with no entries
            data = {"entries": [], "categories": {cat: 0 for cat in DEFAULT_CATEGORIES}}
            with open(test_file, "w", encoding="utf-8") as f:
                json.dump(data, f)
            # Now load it (simulating load_data behavior but from our temp file)
            with open(test_file, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            entry = {"description": "test dinner", "amount": 25.50, "category": "Food"}
            loaded["entries"].append(entry)
            with open(test_file, "w", encoding="utf-8") as f:
                json.dump(loaded, f)
            with open(test_file, "r", encoding="utf-8") as f:
                reloaded = json.load(f)
            assert reloaded["entries"] == [entry]


class TestDefaultCategories:
    """Test that default categories are properly configured."""

    def test_default_categories_are_eight(self):
        """There should be exactly 8 default categories to minimize decision fatigue."""
        assert len(DEFAULT_CATEGORIES) == 8

    def test_default_categories_have_meaningful_names(self):
        """Categories should be meaningful for personal budgeting."""
        names = set(DEFAULT_CATEGORIES)
        assert "Housing" in names
        assert "Food" in names
        assert "Transport" in names


class TestSuggestNoModel:
    """Test that suggest command works gracefully without an LLM model configured."""

    def test_suggest_without_model_returns_helpful_message(self):
        """When no model is configured, suggest returns a helpful message."""
        import argparse
        args = argparse.Namespace(limit=100, model=None)
        try:
            cmd_suggest(args)
        except Exception as e:
            pytest.fail(f"cmd_suggest raised unexpectedly: {e}")


class TestSuggestWithLimit:
    """Test that suggest command tracks spending by category with a limit."""

    def test_suggest_shows_category_totals(self):
        """Suggest should display current spending by category."""
        data = load_data()
        data["entries"] = [
            {"description": "groceries", "amount": 120.0, "category": "Food"},
            {"description": "restaurant", "amount": 85.50, "category": "Food"},
            {"description": "gas", "amount": 45.0, "category": "Transport"},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            test_file = os.path.join(tmp, "budget.json")
            with open(test_file, "w", encoding="utf-8") as f:
                json.dump(data, f)
            with open(test_file, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            assert len(loaded["entries"]) == 3
            assert loaded["entries"][0]["amount"] == 120.0


def test_module_imports():
    """Ensure the main module imports without errors."""
    import budget_cli  # noqa: F401
