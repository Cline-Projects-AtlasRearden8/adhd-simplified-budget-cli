# STATUS: adhd-simplified-budget-cli

## What was built

A Python CLI tool for ADHD-friendly simplified budget tracking, consisting of:

- `budget_cli.py` — Main CLI module with `add`, `list`, and `suggest` commands
- `tests/test_budget.py` — 9 offline pytest tests (all passing)
- `LICENSE` — MIT license with copyright (c) 2026 Asdale Dynamics, LLC
- `README.md` — Full documentation with quick-start commands, configuration guide,
  and environment variable reference
- `idea.md` — Idea validation document with VERDICT: BUILD
- `pyproject.toml` — Package configuration for `pip install`
- `STATUS.md` — This file

### Key design decisions

- **Offline-first**: Data stored locally in ~/.adhd_budget/budget.json; no internet
  required after install
- **Minimal categories**: 8 pre-defined categories to reduce decision fatigue
- **Optional local LLM**: Set ADHD_BUDGET_MODEL=llama2 (or any Ollama-compatible
  model name) to enable budget category suggestions and trade-off analysis via
  local Ollama or any OpenAI-compatible endpoint — no API keys required. The CLI
  first tries 'ollama run <model>', and if unavailable and ADHD_BUDGET_ENDPOINT
  is set, falls back to an OpenAI-compatible HTTP POST request.
- **No subscriptions**: One-time install, forever free
- **Terminal-native**: Runs in any CLI; no Electron, no web browser required

### Installed files

```
/workspace/agent-labs/cline-lab/adhd-simplified-budget-cli/
├── idea.md              # Idea validation (VERDICT: BUILD)
├── LICENSE              # MIT license, Copyright (c) 2026 Asdale Dynamics, LLC
├── pyproject.toml       # Package configuration
├── README.md            # Usage docs with quick-start commands
├── STATUS.md            # This file
├── budget_cli.py        # Main Python CLI module (82 lines)
├── tests/
│   └── test_budget.py   # 9 offline pytest tests
├── .pytest_cache/
└── adhd_simplified_budget_cli.egg-info/
```

## How to run it

### From the project directory (no install needed):

```bash
# Record an expense
python3 budget_cli.py add --description "dinner at restaurant" --amount 45.20

# List all entries
python3 budget_cli.py list

# Get suggestions (no LLM model configured — falls back gracefully)
python3 budget_cli.py suggest --limit 100
```

### With system-wide install (includes `budget` command):

```bash
pip3 install -e . --break-system-packages

# Then use the `budget` command directly:
budget add --description "groceries" --amount 89.50
budget list
budget suggest --limit 200
```

### Enable local LLM suggestions (Ollama example):

```bash
ADHD_BUDGET_MODEL=llama2 budget suggest --limit 100
# or:
ADHD_BUDGET_MODEL=llama2 python3 budget_cli.py suggest --limit 100
```

### Configure a custom OpenAI-compatible endpoint:

```bash
ADHD_BUDGET_MODEL=llama2 ADHD_BUDGET_ENDPOINT=http://localhost:11434 budget suggest --limit 100
```

If Ollama is running locally with a model like `llama2`, the suggest command will
query it for category advice. If Ollama is not available but ADHD_BUDGET_ENDPOINT
is set, the CLI will POST to the endpoint as an OpenAI-compatible chat request.
If neither is available, it degrades gracefully without sending any data off the
machine.

## Verification results

- All 9 pytest tests pass offline (no network, no API keys):
  - TestLoadSaveData::test_load_default_creates_structure — PASSED
  - TestLoadSaveData::test_save_and_load_roundtrip — PASSED
  - TestLoadSaveData::test_save_entry_persists — PASSED
  - TestDefaultCategories::test_default_categories_are_eight — PASSED
  - TestDefaultCategories::test_default_categories_have_meaningful_names — PASSED
  - TestSuggestNoModel::test_suggest_without_model_returns_helpful_message — PASSED
  - TestSuggestWithLimit::test_suggest_shows_category_totals — PASSED
  - test_module_imports — PASSED
- CLI commands work end-to-end: add, list, suggest
- MIT license verified with correct copyright line: Copyright (c) 2026 Asdale Dynamics, LLC,
- README has Usage section with copy-paste commands, Configuration section with
  environment variable documentation
- LICENSE copyright line is exactly Copyright (c) 2026 Asdale Dynamics, LLC,

## Known gaps

- **No Ollama dependency bundled**: The suggest command optionally uses
  'ollama run <model>' if Ollama is installed and running. If Ollama is not
  available, the command degrades gracefully without LLM suggestions.
- **Category editing**: The CLI currently only supports the 8 pre-defined categories
  plus 'Other'. Adding/removing categories would require editing the data file
  manually.
- **No data export/formatting**: Data is stored as JSON; no CSV/Excel export
  functionality yet.
- **No web or GUI alternative**: Currently CLI-only; a future version could add a
  simple Tkinter or web interface.
- **Trade-off analysis**: The suggest command provides basic category spending
  breakdown; advanced trade-off analysis would require more sophisticated LLM
  prompting or a different UX.
