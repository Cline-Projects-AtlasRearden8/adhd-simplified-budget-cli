# ADHD-simplified Budget CLI

A Python command-line tool for ADHD-friendly simplified budget tracking.
Offline-first, low-clutter, no subscriptions, no API keys required.

## Who this is for

Adults with ADHD who find mainstream budgeting apps overwhelming and cluttered.
Especially useful for people who need minimal decisions, offline operation, and a
simple terminal interface. No subscriptions, no API keys, no ongoing costs.

## Quick start

Copy-paste these commands to install and run:

```bash
# 1. Install the package (requires Python 3.9+)
pip install .

# 2. Record your first expense
budget add --description "dinner at restaurant" --amount 45.20

# 3. List all your entries
budget list

# 4. Get suggestions (requires local LLM model configured)
ADHD_BUDGET_MODEL=llama2 budget suggest --limit 100
```

Or use the single-file `budget_cli.py` directly with `python budget_cli.py`.

## Features

- **Offline-first**: All data stored locally in `~/.adhd_budget/budget.json`; no
  internet required after install.
- **Minimal categories**: Pre-defined set of 8 categories to reduce decision
  fatigue.
- **Local LLM optional**: Configure `ADHD_BUDGET_MODEL` to use Ollama or any
  OpenAI-compatible local endpoint — no API keys needed. You can also set
  `ADHD_BUDGET_ENDPOINT` to point at a custom OpenAI-compatible server.
- **No subscriptions**: One-time install, forever free.
- **Terminal-native**: Runs in any CLI; no Electron, no web browser required.

## Configuration

### Enable local LLM suggestions (Ollama example)

```bash
ADHD_BUDGET_MODEL=llama2 budget suggest --limit 100
```

or:

```bash
ADHD_BUDGET_MODEL=llama2 python3 budget_cli.py suggest --limit 100
```

### Configure a custom OpenAI-compatible endpoint

If you're running a local OpenAI-compatible server (e.g., Ollama, Jan, or any
other server implementing the OpenAI API format), set the endpoint:

```bash
ADHD_BUDGET_MODEL=llama2 ADHD_BUDGET_ENDPOINT=http://localhost:11434 budget suggest --limit 100
```

The CLI will first try `ollama run <model>`, and if that fails and an
`ADHD_BUDGET_ENDPOINT` is set, it will POST to `<endpoint>/v1/chat/completions`
as an OpenAI-compatible chat request.

### Available environment variables

| Variable | Description |
|---|---|
| `ADHD_BUDGET_MODEL` | The model name to use (e.g., `llama2`, `mistral`, `phi3`) |
| `ADHD_BUDGET_ENDPOINT` | Optional OpenAI-compatible endpoint URL (e.g., `http://localhost:11434`) |

## CLI Reference

| Command | Description |
|---|---|
| `budget add --description "..." --amount N` | Record a new expense |
| `budget list` | Show all recorded expenses and total |
| `budget suggest --limit N` | Get category suggestions (optional local LLM) |

Set `ADHD_BUDGET_MODEL=llama2` (or any Ollama/model name) to enable LLM
suggestions.

## License

[MIT](LICENSE)

Copyright (c) 2026 Asdale Dynamics, LLC