"""Tests for the LLM explainer – no API key or network needed (the LLM is faked)."""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

import src.explain.llm_explainer as ex

PRODUCT = "Wireless sport earbuds with ear hooks, secure fit for running, sweatproof IPX7"


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(ex, "LOG_PATH", tmp_path / "llm_log.csv")
    monkeypatch.setattr(ex, "BATCH_LOG_PATH", tmp_path / "llm_batch_log.csv")
    monkeypatch.setattr(ex, "MODEL", "gpt-4o-mini")
    ex._cache.clear()


def fake_client(payload: dict | str, tokens=(300, 40), calls=None):
    def create(**kwargs):
        if calls is not None:
            calls.append(kwargs)
        content = payload if isinstance(payload, str) else json.dumps(payload)
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))],
                               usage=SimpleNamespace(prompt_tokens=tokens[0], completion_tokens=tokens[1]))
    return lambda: SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))


def test_ok_result_shape_cost_and_log(monkeypatch):
    monkeypatch.setattr(ex, "_client", fake_client(
        {"matched": ["wireless", "running"], "missing": ["cheap"], "summary": "Good fit."}))
    r = ex.explain("cheap wireless earbuds for running", PRODUCT)
    assert r["ok"] and r["error"] is None
    assert r["matched"] == ["wireless", "running"] and r["missing"] == ["cheap"]
    assert r["cost_usd"] == pytest.approx(300 / 1e6 * 0.15 + 40 / 1e6 * 0.60)
    assert r["grounded"] == 1.0
    assert ex.LOG_PATH.exists()


def test_never_raises_without_key(monkeypatch):
    def boom():
        raise RuntimeError("Missing credentials")
    monkeypatch.setattr(ex, "_client", boom)
    r = ex.explain("earbuds", PRODUCT)
    assert r["ok"] is False and "Missing credentials" in r["error"]
    assert r["matched"] == [] and r["summary"]


def test_bad_json_is_handled(monkeypatch):
    monkeypatch.setattr(ex, "_client", fake_client("not json at all"))
    assert ex.explain("earbuds", PRODUCT)["ok"] is False


def test_item_in_both_lists_is_removed_from_missing(monkeypatch):
    monkeypatch.setattr(ex, "_client", fake_client({"matched": ["wireless"], "missing": ["Wireless", "cheap"], "summary": ""}))
    assert ex.explain("cheap wireless", PRODUCT)["missing"] == ["cheap"]


def test_cache_avoids_second_call(monkeypatch):
    calls = []
    monkeypatch.setattr(ex, "_client", fake_client({"matched": [], "missing": [], "summary": "x"}, calls=calls))
    ex.explain("q", PRODUCT)
    second = ex.explain("q", PRODUCT)
    assert len(calls) == 1 and second["cached"] is True


def test_retry_without_temperature(monkeypatch):
    calls = []
    good = fake_client({"matched": [], "missing": [], "summary": "x"}, calls=calls)

    def create(**kwargs):
        if "temperature" in kwargs:
            raise ValueError("Unsupported value: 'temperature'")
        return good().chat.completions.create(**kwargs)
    monkeypatch.setattr(ex, "_client", lambda: SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create))))
    assert ex.explain("q", PRODUCT)["ok"] is True


def test_explain_many_keeps_order_and_logs_batch(monkeypatch):
    monkeypatch.setattr(ex, "_client", fake_client({"matched": ["earbuds"], "missing": [], "summary": "x"}))
    texts = [PRODUCT, "Studio headphones wired", "Running shoes"]
    out = ex.explain_many("earbuds", texts)
    assert len(out) == 3 and all(r["ok"] for r in out)
    assert ex.BATCH_LOG_PATH.exists()


def test_grounded_ratio():
    assert ex.grounded_ratio(["wireless", "secure fit"], PRODUCT) == 1.0
    assert ex.grounded_ratio(["noise cancelling", "wireless"], PRODUCT) == 0.5
    assert ex.grounded_ratio(["runs"], PRODUCT) == 1.0          # stem match: runs ~ running
    assert ex.grounded_ratio(["hook"], PRODUCT) == 1.0          # hooks ~ hook
    assert ex._stem("shoes") == ex._stem("shoe")
    assert ex.grounded_ratio([], PRODUCT) == 1.0


def test_unknown_model_cost_is_none():
    assert ex.cost_usd(100, 10, model="some-local-model") is None
