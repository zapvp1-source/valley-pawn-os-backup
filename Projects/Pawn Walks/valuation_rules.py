#!/usr/bin/env python3
"""valuation_rules.py — shared flag rules for the pawn walk (added 2026-11-30).

One place for the rules that decide whether a valued item is FLAGGED, so run_daily_intake.py
and feedback/feedback_rules.py can never disagree. Knobs live in valuation_rules.json.
Everything fails soft to the old behaviour (30% / bullion 25%, no dollar floor).
"""
from __future__ import annotations
import json, os, re

_HERE = os.path.dirname(os.path.abspath(__file__))
_CFG_PATH = os.path.join(_HERE, "valuation_rules.json")
_cache: dict = {}


def cfg(key: str | None = None, default=None):
    if "c" not in _cache:
        try:
            _cache["c"] = json.load(open(_CFG_PATH))
        except Exception:
            _cache["c"] = {}
    c = _cache["c"]
    return c if key is None else c.get(key, default)


def flag_threshold(category: str, desc: str, default: float) -> tuple[float, str | None]:
    """Margin below which an item flags, plus the reason when a category rule applies."""
    blob = f"{category or ''} {desc or ''}".upper()
    for rule in cfg("category_flag_margin", []) or []:
        try:
            if re.search(rule["match"], blob, re.I):
                return float(rule["flag_below"]), rule.get("why")
        except Exception:
            continue
    return default, None


def material(cost: float, value: float | None, thr: float) -> bool:
    """True when we paid at least min_dollars_over more than the most we should have paid."""
    if not value or value <= 0:
        return False
    floor = float(cfg("min_dollars_over", 0) or 0)
    return (cost or 0) - (1.0 - thr) * value >= floor - 1e-9
