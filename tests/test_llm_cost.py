import json

from ops_llm_cost_calc import estimate, forecast_monthly
from ops_llm_cost_calc.cli import main


def test_estimate_math():
    result = estimate("gpt-4o-mini", 1_000_000, 1_000_000)
    assert result["input_cost"] == 0.15
    assert result["output_cost"] == 0.6
    assert result["total_cost"] == 0.75


def test_unknown_model_falls_back():
    result = estimate("mystery-model", 1000, 1000)
    assert result["priced_as"] == "unknown"


def test_forecast():
    records = [{"model": "gpt-4o-mini", "input_tokens": 1000, "output_tokens": 500}] * 30
    report = forecast_monthly(records, days_observed=30)
    assert report["summary"]["requests"] == 30
    assert report["monthly_forecast"] == report["summary"]["total_cost"]


def test_cli(tmp_path, capsys):
    usage = tmp_path / "usage.jsonl"
    usage.write_text(
        json.dumps({"model": "gpt-4o", "input_tokens": 1000, "output_tokens": 200}) + "\n"
    )
    assert main(["forecast", str(usage), "--days", "1", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["summary"]["requests"] == 1
    assert (
        main(
            [
                "estimate",
                "--model",
                "gpt-4o-mini",
                "--input-tokens",
                "1000000",
                "--output-tokens",
                "0",
            ]
        )
        == 0
    )
