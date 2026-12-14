"""CLI for ops-llm-cost-calc."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import estimate, forecast_monthly, load_prices, parse_usage_jsonl


def build_parser():
    p = argparse.ArgumentParser(prog="ops-llm-cost-calc", description="Estimate LLM token costs.")
    sub = p.add_subparsers(dest="command", required=True)
    est = sub.add_parser("estimate", help="price one request")
    est.add_argument("--model", default="gpt-4o-mini")
    est.add_argument("--input-tokens", type=int, required=True)
    est.add_argument("--output-tokens", type=int, required=True)
    est.add_argument("--prices", type=Path)
    est.add_argument("--json", action="store_true")
    forecast = sub.add_parser("forecast", help="forecast from a JSONL usage log")
    forecast.add_argument("usage", nargs="?", default="-", help="JSONL file, or - for stdin")
    forecast.add_argument("--days", type=int, default=30, help="days the log covers")
    forecast.add_argument("--prices", type=Path)
    forecast.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        prices = load_prices(args.prices)
        if args.command == "estimate":
            result = estimate(args.model, args.input_tokens, args.output_tokens, prices)
            print(
                json.dumps(result, indent=2)
                if args.json
                else f"{result['model']}: ${result['total_cost']:.6f} "
                f"(in ${result['input_cost']:.6f} + out ${result['output_cost']:.6f})"
            )
            return 0
        text = (
            sys.stdin.read() if args.usage == "-" else Path(args.usage).read_text(encoding="utf-8")
        )
        result = forecast_monthly(parse_usage_jsonl(text), days_observed=args.days, prices=prices)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            summary = result["summary"]
            print(
                f"requests={summary['requests']} tokens={summary['total_tokens']} "
                f"cost=${summary['total_cost']:.6f}"
            )
            print(
                f"daily=${result['daily_cost']:.6f} "
                f"monthly_forecast=${result['monthly_forecast']:.6f}"
            )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
