# ops-llm-cost-calc

Token-to-USD estimator and monthly forecast CLI from JSONL usage logs with editable price tables.
A Python package for DevOps, observability, and release operations that runs locally, with a test suite designed to pass completely offline.

## Problem

LLM spend hides in per-request token counts. This calculator prices single requests and extrapolates JSONL usage logs into daily/monthly forecasts.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Price one request:

```bash
ops-llm-cost-calc estimate --model gpt-4o-mini --input-tokens 100000 --output-tokens 50000
```

3. Forecast from a usage log:

```bash
ops-llm-cost-calc forecast usage.jsonl --days 7 --json
```

## Architecture

Prices are USD per 1M tokens, keyed by model with an `unknown` fallback. A JSON price file (`{"model": [in, out]}`) overrides defaults via `--prices`. Forecasts divide observed cost by days covered, then scale to 30-day months and 365-day years.

## Usage

```python
from ops_llm_cost_calc import estimate

print(estimate("gpt-4o-mini", 1000, 500)["total_cost"])
```

CLI commands: `estimate [--model M] --input-tokens N --output-tokens N` and `forecast [FILE] [--days N]`, both with `--prices PATH` and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
