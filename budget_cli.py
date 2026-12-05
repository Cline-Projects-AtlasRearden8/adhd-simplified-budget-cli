"""ADHD-simplified budget CLI — offline-first, low-clutter, local-LLM-optional.

Usage:
    budget add --description "dinner" --amount 45.20
    budget list
    budget suggest --limit 100

See README.md for full documentation.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

# Offline-first data path: always under the user's home directory, no network required.
DATA_DIR = Path.home() / ".adhd_budget"
DATA_FILE = DATA_DIR / "budget.json"

# Pre-defined minimal categories to reduce decision fatigue.
DEFAULT_CATEGORIES = [
    "Housing",
    "Food",
    "Transport",
    "Utilities",
    "Healthcare",
    "Personal",
    "Entertainment",
    "Other",
]


def load_data() -> dict:
    """Load budget data from local JSON file, creating defaults if missing."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
    # Return fresh data structure
    return {"categories": {cat: 0 for cat in DEFAULT_CATEGORIES}, "entries": []}


def save_data(data: dict) -> None:
    """Persist budget data to local JSON file."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def list_entries(data: dict) -> None:
    """Print budget entries in a low-clutter format."""
    entries = data.get("entries", [])
    if not entries:
        print("No entries yet. Use `budget add` to record an expense.")
        return
    total = sum(e["amount"] for e in entries)
    print("=== Budget Summary ===")
    print(f"Total spent: ${total:.2f}")
    print()
    for i, e in enumerate(entries, 1):
        print(f"{i}. {e['description']}: ${e['amount']:.2f} ({e['category']})")
    print("====================")


def cmd_add(args: argparse.Namespace) -> None:
    """Add a new budget entry."""
    data = load_data()
    category = args.category if args.category else "Other"
    entry = {
        "description": args.description,
        "amount": float(args.amount),
        "category": category,
    }
    data["entries"].append(entry)
    save_data(data)
    print(f"Added: {args.description} — ${args.amount:.2f} ({category})")


def cmd_list(_: argparse.Namespace) -> None:
    """List all budget entries."""
    data = load_data()
    list_entries(data)


def cmd_suggest(args: argparse.Namespace) -> None:
    """Suggest category or trade-off using optional local LLM."""
    import subprocess

    data = load_data()
    limit = float(args.limit) if args.limit else None

    # Try to invoke a local OpenAI-compatible endpoint (Ollama included).
    model = os.getenv("ADHD_BUDGET_MODEL", None)
    endpoint = os.getenv("ADHD_BUDGET_ENDPOINT", None)

    if model:
        suggestion = None
        # Build a concise prompt; no API key needed for local endpoints.
        prompt = (
            "You are a budgeting assistant for someone with ADHD. "
            f"Based on recent entries, suggest a category keeping total under ${limit or 'any'}.\n"
        )
        # First try Ollama (or any OpenAI-compatible local binary)
        if not endpoint:
            try:
                # If Ollama (or any OpenAI-compatible local) is available:
                proc = subprocess.run(
                    ["ollama", "run", model],
                    input=prompt,
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                if proc.returncode == 0 and proc.stdout.strip():
                    suggestion = proc.stdout.strip()
            except Exception:
                suggestion = None
        # Fall back to a generic OpenAI-compatible HTTP endpoint
        if suggestion is None and endpoint:
            try:
                import requests

                messages = [
                    {"role": "user", "content": prompt}
                ]
                payload = {"model": model, "messages": messages, "stream": False}
                resp = requests.post(
                    rstrip(endpoint, "/") + "/v1/chat/completions",
                    json=payload,
                    timeout=30,
                )
                if resp.status_code == 200:
                    body = resp.json()
                    suggestion = body.get("choices", [{}])[0].get(
                        "message", {}
                    ).get("content", "")
            except Exception:
                suggestion = None

        if not suggestion:
            suggestion = (
                f"[LLM unavailable, using default: "
                f"{data.get('categories', {}).get('Other', 'Other')}]"
            )
    else:
        suggestion = "No LLM model configured. Set ADHD_BUDGET_MODEL=llama2 or similar."

    # Show simple advice based on current data.
    entries = data.get("entries", [])
    by_category = {}
    for e in entries:
        cat = e["category"]
        by_category[cat] = by_category.get(cat, 0) + e["amount"]
    total = sum(by_category.values())
    print(f"\n=== Suggested category guidance (limit: ${limit or 'any'}) ===")
    print("Current spending by category (year-to-date simulated):")
    for cat, spent in sorted(by_category.items(), key=lambda x: -x[1]):
        pct = (spent / total * 100) if total else 0
        print(f"  {cat}: ${spent:.2f} ({pct:.0f}%)")
    print(f"\nLLM suggestion: {suggestion}\n")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="ADHD-simplified budget tracking CLI",
    )
    sub = parser.add_subparsers(dest="command")

    # add command
    p_add = sub.add_parser("add", help="Record a new expense")
    p_add.add_argument("--description", required=True, help="What was this expense?")
    p_add.add_argument("--amount", required=True, type=float, help="Amount spent")
    p_add.add_argument(
        "--category",
        choices=DEFAULT_CATEGORIES + ["Other"],
        default="Other",
        help=f"Category (default: Other). Choose from: {', '.join(DEFAULT_CATEGORIES)}",
    )

    # list command
    sub.add_parser("list", help="List all recorded expenses")

    # suggest command
    p_suggest = sub.add_parser("suggest", help="Get budget suggestions (optional local LLM)")
    p_suggest.add_argument("--limit", type=float, help="Suggest keeping spending under this amount")
    p_suggest.add_argument(
        "--model",
        help="Override LLM model via env ADHD_BUDGET_MODEL; also accepted as flag",
    )

    args = parser.parse_args()

    if args.command == "add":
        cmd_add(args)
    elif args.command == "list":
        cmd_list(args)
    elif args.command == "suggest":
        # Allow --model flag to set the model env var temporarily
        if args.model:
            os.environ["ADHD_BUDGET_MODEL"] = args.model
        cmd_suggest(args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
