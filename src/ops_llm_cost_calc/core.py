"""LLM token-to-USD cost estimation and monthly forecasting."""

from __future__ import annotations

import json
from collections import defaultdict

# USD per 1M tokens: (input, output). Editable defaults; override via price tables.
DEFAULT_PRICES = {
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4o": (2.50, 10.00),
    "claude-sonnet": (3.00, 15.00),
    "claude-haiku": (0.80, 4.00),
    "unknown": (1.00, 3.00),
}


def load_prices(path=None):
    prices = dict(DEFAULT_PRICES)
    if path:
        with open(path, encoding="utf-8") as handle:
            data = json.loads(handle.read())
        for model, pair in data.items():
            prices[str(model)] = (float(pair[0]), float(pair[1]))
    return prices


def cost_for(model, input_tokens, output_tokens, prices=None):
    table = prices or DEFAULT_PRICES
    in_price, out_price = table.get(model, table["unknown"])
    return int(input_tokens) / 1_000_000 * in_price + int(output_tokens) / 1_000_000 * out_price


def estimate(model, input_tokens, output_tokens, prices=None):
    table = prices or DEFAULT_PRICES
    in_price, out_price = table.get(model, table["unknown"])
    return {
        "model": model,
        "input_tokens": int(input_tokens),
        "output_tokens": int(output_tokens),
        "input_cost": round(int(input_tokens) / 1_000_000 * in_price, 6),
        "output_cost": round(int(output_tokens) / 1_000_000 * out_price, 6),
        "total_cost": round(cost_for(model, input_tokens, output_tokens, table), 6),
        "priced_as": model if model in table else "unknown",
    }


def summarize_usage(records, prices=None):
    table = prices or DEFAULT_PRICES
    per_model = defaultdict(
        lambda: {"requests": 0, "input_tokens": 0, "output_tokens": 0, "cost": 0.0}
    )
    for record in records or []:
        model = str(record.get("model", "unknown"))
        entry = per_model[model]
        entry["requests"] += 1
        entry["input_tokens"] += int(record.get("input_tokens", 0) or 0)
        entry["output_tokens"] += int(record.get("output_tokens", 0) or 0)
        entry["cost"] += cost_for(
            model, record.get("input_tokens", 0), record.get("output_tokens", 0), table
        )
    models = {name: {**v, "cost": round(v["cost"], 6)} for name, v in per_model.items()}
    total_tokens = sum(v["input_tokens"] + v["output_tokens"] for v in models.values())
    total_cost = round(sum(v["cost"] for v in models.values()), 6)
    requests = sum(v["requests"] for v in models.values())
    return {
        "models": models,
        "total_tokens": total_tokens,
        "total_cost": total_cost,
        "requests": requests,
        "avg_cost_per_request": round(total_cost / requests, 6) if requests else 0.0,
    }


def forecast_monthly(records, days_observed=30, prices=None):
    summary = summarize_usage(records, prices)
    if days_observed <= 0:
        raise ValueError("days_observed must be positive")
    daily = summary["total_cost"] / days_observed
    return {
        "days_observed": days_observed,
        "daily_cost": round(daily, 6),
        "monthly_forecast": round(daily * 30, 6),
        "annual_forecast": round(daily * 365, 6),
        "summary": summary,
    }


def parse_usage_jsonl(text):
    records = []
    for line in str(text).splitlines():
        stripped = line.strip()
        if stripped:
            records.append(json.loads(stripped))
    return records
