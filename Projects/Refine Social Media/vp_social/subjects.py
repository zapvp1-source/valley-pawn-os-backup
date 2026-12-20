"""One use per subject, per page, ever.

Joshua 2026-12-01: "we should never repeat a post ever". 2026-12-18: the Lexington page had run the same
mural 8+ times, reworded each time. The old duplicate check compared exact wording (text_hash), so a
reworded post on the same subject passed. This module compares SUBJECTS: the named places, people and
things a community post is about.

Rules
  * Applies to community posts on store pages and their Google profiles.
  * A post tied to a real date within the next few days (a game tonight, a market on Saturday, Dec. 19)
    is news, not a repeat: it is exempt. Historical dates ("August 1, 1818") do not count.
  * A post with a price ($) is a business post: exempt.
  * Anything else is evergreen. It is blocked if it shares a named subject with any earlier community
    post on the same page, or with an earlier slot for that page in the same plan.

Additive: nothing here writes to Publer or the ledger. publish.plan_level_checks calls check_plan().
"""
from __future__ import annotations
import datetime as dt
import re
import sqlite3

from . import config

LANES_CHECKED = {"community"}
_HISTORY_LANES = ("community", "community_share")

_MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
_MONTH_DAY = re.compile(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})(?!\d)(?:\s*(?:,|-|to|through|–)?\s*(\d{4}))?", re.I)
_RELATIVE = re.compile(r"\b(tonight|tomorrow|this (?:mon|tues|wednes|thurs|fri|satur|sun)day|this weekend)\b", re.I)

# Words that never make a subject on their own (towns, the brand, calendar words, sentence openers).
_GENERIC = {
    "valley pawn", "virginia", "culpeper", "waynesboro", "harrisonburg", "lexington", "roanoke",
    "downtown", "main street", "local", "friday", "saturday", "sunday", "monday", "tuesday", "wednesday",
    "thursday", "christmas", "thanksgiving", "new year", "shenandoah valley", "the valley", "blue ridge",
    "culpeper county", "rockbridge county", "augusta county", "rockingham county", "roanoke valley",
    "downtown culpeper", "downtown waynesboro", "downtown harrisonburg", "downtown lexington",
    "downtown roanoke", "united states", "civil war", "main", "labor day", "memorial day",
    "fridays", "saturdays", "sundays", "mondays", "tuesdays", "wednesdays", "thursdays", "facebook", "google",
} | set(_MONTHS) | {"january", "february", "march", "april", "june", "july", "august", "september",
                    "october", "november", "december"}
_SINGLE_GENERIC = {"washington", "institute", "broadway", "charlottesville", "richmond", "staunton", "america", "american", "december", "virginians"}
_STARTERS = {"the", "a", "an", "on", "at", "in", "from", "there's", "theres", "this", "that", "here's",
             "heres", "local", "downtown", "most", "some", "plenty", "walk", "look", "up", "one", "two",
             "it", "its", "it's", "if", "when", "ask", "did", "do", "what", "which", "who", "how", "our",
             "we", "you", "your", "and", "but", "so", "for", "with", "by", "of", "to", "quick", "heads",
             "good", "community", "history", "landmark", "note", "today", "every", "both", "as", "after",
             "before", "since", "they", "he", "she", "his", "her", "their", "others", "nobody", "everybody",
             "settle", "tell", "still", "now", "then", "once", "not", "no", "yes", "is", "are", "was", "were"}
_JOIN = {"of", "the", "de", "at", "and", "&", "la", "du", "von", "van", "on"}
_TRAIL = {"street", "streets", "st", "avenue", "ave", "road", "rd"}
_WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’.\-]*|&")


def is_timely(text: str, on: dt.date) -> bool:
    """True when the post names a real date within -1..+10 days of its post date, or says tonight/tomorrow."""
    t = text or ""
    if _RELATIVE.search(t):
        return True
    for m in _MONTH_DAY.finditer(t):
        if m.group(3) and int(m.group(3)) < on.year:
            continue                                    # "March 23, 1896" is history, not news
        mon = _MONTHS[m.group(1).lower()[:3]]
        for yr in (on.year, on.year + 1):
            try:
                d = dt.date(yr, mon, int(m.group(2)))
            except ValueError:
                continue
            if -1 <= (d - on).days <= 10:
                return True
    return False


def _norm(tokens: list[str]) -> str:
    toks = [t.lower().replace("’", "'").strip(".-'") for t in tokens]
    toks = [t[:-2] if t.endswith("'s") else t for t in toks]
    while toks and toks[0] in _STARTERS | _JOIN:
        toks.pop(0)
    while toks and (toks[-1] in _JOIN or toks[-1] in _TRAIL):
        toks.pop()
    if toks[:2] == ["valley", "pawn"]:
        toks = toks[2:]
    if toks and toks[-1] in ("va", "virginia"):
        toks = toks[:-1]
    return " ".join(t for t in toks if t and not t.endswith("-area"))


def subjects(text: str) -> set[str]:
    """Named subjects in a caption: runs of capitalised words ('Millinery De Rousselot', 'Rockfish Gap',
    'Main and Washington') plus single distinctive names of 6+ letters used mid-sentence ('Pumpkinseeds')."""
    out: set[str] = set()
    for sent in re.split(r"(?<=[.!?:])\s+|\n+", text or ""):
        words = _WORD.findall(sent)
        run: list[str] = []
        runs: list[tuple[int, list[str]]] = []
        start = 0
        for i, w in enumerate(words + ["."]):
            cap = w[:1].isupper()
            if cap or (run and w.lower() in _JOIN):
                if not run:
                    start = i
                run.append(w)
            else:
                if run:
                    runs.append((start, run))
                run = []
        for start, r in runs:
            while r and r[-1].lower() in _JOIN:
                r = r[:-1]
            caps = [w for w in r if w[:1].isupper()]
            n = _norm(r)
            if not n or n in _GENERIC or n.isdigit():
                continue
            if len(n.split()) >= 2 and len([w for w in caps if w.lower() not in _STARTERS]) >= 2:
                out.add(n)
            elif len(n.split()) == 1 and len(n) >= 6 and start > 0 and n not in _GENERIC | _SINGLE_GENERIC and n not in _STARTERS:
                out.add(n)
    # drop subjects made only of generic words ("lexington virginia")
    return {s for s in out if not all(w in _GENERIC or w in _JOIN for w in s.split())}


def _family(account_key: str) -> str:
    return account_key[4:] if account_key.startswith("GBP_") else account_key


def history(account_key: str, ledger_path=None) -> list[tuple[str, str, set[str]]]:
    """[(date, text, subjects)] for every earlier community-type post on this exact account."""
    con = sqlite3.connect(f"file:{ledger_path or config.LEDGER_PATH}?mode=ro", uri=True)
    try:
        rows = con.execute(
            "select scheduled_date, text, lane from posts where account_key=? and text is not null "
            "and coalesce(state,'') not in ('failed','draft') "
            "and (lane in (?,?) or (lane is null and type='status'))", (account_key, *_HISTORY_LANES)).fetchall()
    finally:
        con.close()
    out = []
    for d, t, _lane in rows:
        if "$" in t:
            continue
        out.append((d or "", t, subjects(t)))
    return out


def conflicts(text: str, account_key: str, on: dt.date, hist=None, ledger_path=None) -> list[str]:
    """Reasons this caption repeats a subject already used on this page. [] = clear."""
    if not text or "$" in text or is_timely(text, on):
        return []
    subs = subjects(text)
    if not subs:
        return []
    hist = history(account_key, ledger_path) if hist is None else hist
    hits: dict[str, str] = {}
    for d, t, hs in hist:
        if d >= on.isoformat() and t.strip() == text.strip():
            continue                                    # this very post, already in the ledger
        if d > on.isoformat():
            continue
        if d == on.isoformat():
            continue                                    # same-day rows are this post's own sync copies
        for s in subs & hs:
            if s not in hits or d < hits[s]:
                hits[s] = d
    return [f"subject already used on this page: '{s}' (first ran {d})" for s, d in sorted(hits.items())]


def check_plan_map(plan: dict, ledger_path=None) -> dict:
    """{(slot_id, account): [reasons]} for every community caption that repeats a subject."""
    out: dict = {}
    seen: dict[str, dict[str, str]] = {}
    cache: dict[str, list] = {}
    slots = sorted((s for s in plan.get("slots", []) if s.get("lane") in LANES_CHECKED),
                   key=lambda s: s.get("scheduled_at") or "")
    for s in slots:
        try:
            on = dt.datetime.fromisoformat(s["scheduled_at"]).date()
        except Exception:
            continue
        for acct, cap in (s.get("captions") or {}).items():
            if not cap or not (acct in config.STORES or acct.startswith("GBP_")):
                continue
            key = (s["slot_id"], acct)
            if acct not in cache:
                try:
                    cache[acct] = history(acct, ledger_path)
                except Exception as e:                  # ledger unreadable: fail closed for this caption
                    cache[acct] = None
                    out.setdefault(key, []).append(f"subject check could not read the ledger ({e})")
            if cache[acct] is None:
                out.setdefault(key, []).append("subject check unavailable")
                continue
            for why in conflicts(cap, acct, on, cache[acct]):
                out.setdefault(key, []).append(why + " -- write about something dated this week, or a business post")
            if "$" in cap or is_timely(cap, on):
                continue
            mine = seen.setdefault(acct, {})
            for sub in subjects(cap):
                if sub in mine and mine[sub] != s["slot_id"]:
                    out.setdefault(key, []).append(f"subject '{sub}' is also in {mine[sub]} this week -- one use per page")
                mine.setdefault(sub, s["slot_id"])
    return out


def check_plan(plan: dict, ledger_path=None) -> list[str]:
    return [f"{sid}/{acct}: {why}" for (sid, acct), whys in check_plan_map(plan, ledger_path).items() for why in whys]


def used_subjects(store: str, ledger_path=None, limit: int = 120) -> list[str]:
    """Subjects this store's Facebook page and Google profile have already run (for the writer's contract)."""
    counts: dict[str, int] = {}
    for acct in (store, f"GBP_{store}"):
        try:
            for d, t, hs in history(acct, ledger_path):
                on = dt.date.fromisoformat(d) if d else dt.date.today()
                if is_timely(t, on):
                    continue
                for s in hs:
                    counts[s] = counts.get(s, 0) + 1
        except Exception:
            pass
    return [s for s, _ in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))][:limit]


def repeats_in_window(date_from: str, date_to: str, ledger_path=None) -> list[str]:
    """For the Monday report: community posts in the window that reused a subject. [] is the target."""
    out = []
    for acct in config.STORES + [f"GBP_{s}" for s in config.STORES]:
        try:
            hist = history(acct, ledger_path)
        except Exception:
            continue
        done = set()
        for d, t, hs in sorted(hist):
            if not (date_from <= d <= date_to) or (d, t[:60]) in done:
                continue
            done.add((d, t[:60]))
            why = conflicts(t, acct, dt.date.fromisoformat(d), hist)
            if why:
                out.append(f"{acct} {d}: {why[0]}")
    return out
