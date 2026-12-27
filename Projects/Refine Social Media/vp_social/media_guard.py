"""One use per image, per page, ever.

Joshua 2026-12-26: "I'm still seeing old images being used on posts; we need a clear and solid process."
Found: Brand posts drew from 39 library heroes made July-September under a "not used in 30 days" rule, so the
same July graphics ran 7-8 times; Pinterest re-pinned the same product photo up to 4 times.

Rule: a picture (matched by file content, and by file name for library files) runs on a given account once.
A slot whose picture already ran on that account in an earlier week, or twice in the same plan, is skipped by
the publisher. Videos are covered too. Nothing here writes to Publer or the ledger.
"""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path

from . import config

_GENERIC_NAME = re.compile(r"^(engagement-\d+|card\d*|image\d*)\.", re.I)   # names reused weekly for NEW files
_cache: dict[str, str | None] = {}


def _hash(path: str | None) -> str | None:
    if not path:
        return None
    if path not in _cache:
        p = Path(path)
        if not p.is_absolute():
            p = config.RSM / p
        elif not p.exists():                 # same file seen from another mount of the Projects folder
            parts = p.parts
            if "Projects" in parts:
                p = config.RSM.parent.joinpath(*parts[parts.index("Projects") + 1:])
        try:
            _cache[path] = hashlib.md5(p.read_bytes()).hexdigest()
        except Exception:
            _cache[path] = None
    return _cache[path]


def _keys(path: str | None) -> set[str]:
    if not path:
        return set()
    ks = set()
    h = _hash(path)
    if h:
        ks.add("h:" + h)
    name = Path(str(path)).name
    if not _GENERIC_NAME.match(name):
        ks.add("n:" + name.lower())
    return ks


def history(before_week: str) -> dict[str, dict[str, str]]:
    """{account: {image key: first week used}} from every plan file dated before `before_week`."""
    used: dict[str, dict[str, str]] = {}
    for f in sorted(config.PLANS_DIR.glob("*.json")):
        if f.name.endswith("_results.json"):
            continue
        try:
            p = json.loads(f.read_text())
        except Exception:
            continue
        wk = p.get("week") or ""
        if not wk or wk >= before_week:
            continue
        for s in p.get("slots", []):
            for k in _keys(s.get("media_path")):
                for a in s.get("accounts", []):
                    used.setdefault(a, {}).setdefault(k, wk)
    return used


def check_plan_map(plan: dict) -> dict:
    """{(slot_id, account): [reasons]} for every slot whose picture already ran on that account."""
    out: dict = {}
    hist = history(plan.get("week") or "9999")
    seen: dict[str, dict[str, str]] = {}
    for s in sorted(plan.get("slots", []), key=lambda s: s.get("scheduled_at") or ""):
        if not s.get("media_path"):
            continue
        ks = _keys(s.get("media_path"))
        name = Path(str(s["media_path"])).name
        if "engagement_lane" in str(s["media_path"]).replace("\\", "/"):
            # the navy text card: 31 near-identical cards ran Aug-Dec 2026 and read as one repeated image
            for a in s.get("accounts", []):
                out.setdefault((s["slot_id"], a), []).append(
                    "text-card template retired -- use a real photo from this week's deals, or no picture at all")
            continue
        if not ks:
            continue
        for a in s.get("accounts", []):
            prior = [hist.get(a, {}).get(k) for k in ks if hist.get(a, {}).get(k)]
            if prior:
                out.setdefault((s["slot_id"], a), []).append(
                    f"image already used on this page ({name}, first ran week of {min(prior)}) -- use a new picture")
            mine = seen.setdefault(a, {})
            dup = [mine[k] for k in ks if k in mine and mine[k] != s["slot_id"]]
            if dup:
                out.setdefault((s["slot_id"], a), []).append(f"same image as {dup[0]} this week on this page ({name})")
            for k in ks:
                mine.setdefault(k, s["slot_id"])
    return out


def check_plan(plan: dict) -> list[str]:
    return [f"{sid}/{acct}: {why}" for (sid, acct), whys in check_plan_map(plan).items() for why in whys]


def unused_heroes(account: str, before_week: str) -> list[str]:
    """Library heroes that have never run on this account (for the writer's contract)."""
    used = history(before_week).get(account, {})
    out = []
    try:
        files = sorted(p for p in config.HERO_LIBRARY.rglob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg"))
    except Exception:
        files = []
    for p in files:
        if not any(k in used for k in _keys(str(p))):
            out.append(str(p))
    return out


def repeats_in_week(week: str) -> list[str]:
    for f in config.PLANS_DIR.glob(f"plan_{week}.json"):
        try:
            return check_plan(json.loads(f.read_text()))
        except Exception:
            return []
    return []


def used_item_keys(lane: str) -> set[str]:
    """Every item_key a lane has ever put in a plan (so the planner never picks the same item twice)."""
    out: set[str] = set()
    for f in config.PLANS_DIR.glob("*.json"):
        if f.name.endswith("_results.json"):
            continue
        try:
            p = json.loads(f.read_text())
        except Exception:
            continue
        for s in p.get("slots", []):
            if s.get("lane") == lane and s.get("item_key"):
                out.add(s["item_key"])
    return out
