"""Handlers for the linkedin-studio plugin.

Two local, side-effect-free tools:

    linkedin_humanize      clean a draft and score it with the bundled detector
    linkedin_message_check check a draft against its channel rules

Both load the skill's own scripts (skills/linkedin-studio/scripts/*.py) by path
so the plugin and the skill run identical code. Nothing here touches the
network, sends a message, or writes candidate data anywhere.
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from functools import partial
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from . import schemas as _schemas

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE / "skills" / "linkedin-studio" / "scripts"

DEFAULT_INVITE_LIMIT = 200
DEFAULT_INMAIL_LIMIT = 1900
DEFAULT_PASS_FLOOR = 55

# channel -> (hard limit value, unit)
CHANNEL_LIMITS: Dict[str, Tuple[Optional[int], str]] = {
    "invite": (None, "chars"),          # resolved from config, default 200
    "inmail": (None, "chars"),          # resolved from config, default 1900
    "first_message": (None, "chars"),
    "followup": (None, "chars"),
    "email": (120, "words"),
    "text": (300, "chars"),
    "post": (None, "chars"),            # no researched cap; reported, not enforced
}

BANNED_OPENERS = [
    "i hope this message finds you well",
    "i came across your profile",
    "i was impressed by",
    "reaching out because",
    "exciting opportunity",
    "partnership opportunity",
    "just bumping this",
    "just checking in",
    "rockstar",
    "ninja",
]

ASK_RE = re.compile(
    r"\?|worth a|worth \d+|open to|quick call|\d+\s*minute call|\d+\s*min call|"
    r"jump on a call|want the (brief|details)|can we (talk|chat)|let me know",
    re.IGNORECASE,
)
LINK_RE = re.compile(r"https?://|www\.", re.IGNORECASE)
TYPO_TELLS = {
    "em dash": "\u2014",
    "en dash": "\u2013",
    "curly apostrophe": "\u2019",
    "curly quote": "\u201c",
    "ellipsis character": "\u2026",
    "non-breaking space": "\u00a0",
}
OPT_OUT_RE = re.compile(r"\bstop\b|opt[ -]?out|unsubscribe|won't write again|will not write again", re.IGNORECASE)

_MODULES: Dict[str, Any] = {}


def _load_script(filename: str, alias: str) -> Any:
    """Import a script from the skill's scripts/ directory by path."""
    if alias in _MODULES:
        return _MODULES[alias]
    path = SCRIPTS / filename
    if not path.is_file():
        raise FileNotFoundError("skill script missing: %s" % path)
    spec = importlib.util.spec_from_file_location(alias, path)
    if spec is None or spec.loader is None:
        raise ImportError("cannot load %s" % path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[alias] = module
    spec.loader.exec_module(module)
    _MODULES[alias] = module
    return module


def _humanizer() -> Any:
    return _load_script("humanize.py", "linkedin_studio_humanize")


def _detector() -> Any:
    return _load_script("detect.py", "linkedin_studio_detect")


def _error(message: str, **extra: Any) -> str:
    payload: Dict[str, Any] = {"ok": False, "error": {"message": message}}
    payload.update(extra)
    return json.dumps(payload, ensure_ascii=False)


def _ok(payload: Dict[str, Any]) -> str:
    payload = dict(payload)
    payload["ok"] = True
    return json.dumps(payload, ensure_ascii=False)


def _config_int(getter: Optional[Callable[..., Any]], key: str, default: int) -> int:
    if not callable(getter):
        return default
    try:
        value = getter(key, default)
        return int(value)
    except Exception:
        return default


def _require_text(args: Dict[str, Any], field: str = "text") -> str:
    value = args.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError("'%s' must be a non-empty string" % field)
    return value


def _tell(item: Any) -> str:
    if isinstance(item, dict):
        for key in ("tell", "name", "pattern", "desc", "description"):
            if isinstance(item.get(key), str):
                return item[key]
        return json.dumps(item, ensure_ascii=False)[:120]
    return str(item)


# --------------------------------------------------------------------------
# tool 1: humanizer gate
# --------------------------------------------------------------------------


def linkedin_humanize(args: Dict[str, Any], *, config_getter: Optional[Callable[..., Any]] = None, **_: Any) -> str:
    try:
        text = _require_text(args)
        compare = args.get("compare_text")
        if compare is not None and not isinstance(compare, str):
            raise ValueError("'compare_text' must be a string when given")

        humanizer = _humanizer()
        detector = _detector()
        lexicon = humanizer.load_lexicon()

        cleaned, report = humanizer.humanize(text, lexicon)
        results, overall, verdict = detector.run(cleaned, lexicon)

        floor = _config_int(config_getter, "detect_pass_floor", DEFAULT_PASS_FLOOR)
        words = len(detector.words(cleaned))
        sentences = len(detector.sentences(cleaned))
        artefacts = sum(
            len(entry.get("hits", [])) if isinstance(entry.get("hits"), list) else int(entry.get("count", 0))
            for bucket in ("invisible", "typographic", "lexical")
            for entry in report.get(bucket, [])
        )
        panel = {name: {"score": round(score, 1), "detail": detail} for name, (score, detail) in results.items()}
        short_copy = sentences < 4

        if verdict == "PASS":
            reading = "PASS"
        elif short_copy:
            reading = (
                "short-copy cap: PASS is unreachable under 4 sentences (burstiness floors at 50). "
                "Judge on SLOP DENSITY 100, FINGERPRINT 100, VOICE >= %d, and the channel limits." % floor
            )
        else:
            weakest = min(panel, key=lambda key: panel[key]["score"])
            reading = "%s is %s; fix that first" % (weakest, verdict)

        payload: Dict[str, Any] = {
            "cleaned": cleaned.strip(),
            "words": words,
            "sentences": sentences,
            "artefacts_removed": artefacts,
            "structural_tells": [_tell(item) for item in report.get("structures", [])],
            "panel": panel,
            "overall": round(overall, 1),
            "verdict": verdict,
            "pass_floor": floor,
            "short_copy": short_copy,
            "reading": reading,
        }

        if isinstance(compare, str) and compare.strip():
            before_results, before_overall, before_verdict = detector.run(compare, lexicon)
            payload["compare"] = {
                "overall": round(before_overall, 1),
                "verdict": before_verdict,
                "delta": round(overall - before_overall, 1),
                "panel": {name: round(score, 1) for name, (score, _d) in before_results.items()},
            }
        return _ok(payload)
    except ValueError as exc:
        return _error(str(exc))
    except FileNotFoundError as exc:
        return _error(str(exc))
    except Exception as exc:  # never raise into the host
        return _error("humanizer failed: %s: %s" % (type(exc).__name__, exc))


# --------------------------------------------------------------------------
# tool 2: channel shape checker
# --------------------------------------------------------------------------


def _resolve_limit(kind: str, config_getter: Optional[Callable[..., Any]]) -> Tuple[Optional[int], str]:
    if kind == "invite":
        return _config_int(config_getter, "invite_char_limit", DEFAULT_INVITE_LIMIT), "chars"
    if kind == "inmail":
        return _config_int(config_getter, "inmail_char_limit", DEFAULT_INMAIL_LIMIT), "chars"
    value, unit = CHANNEL_LIMITS.get(kind, (None, "chars"))
    return value, unit


def linkedin_message_check(args: Dict[str, Any], *, config_getter: Optional[Callable[..., Any]] = None, **_: Any) -> str:
    try:
        text = _require_text(args)
        kind = str(args.get("kind") or "invite").strip().lower()
        if kind not in CHANNEL_LIMITS:
            raise ValueError(
                "'kind' must be one of: %s" % ", ".join(sorted(CHANNEL_LIMITS))
            )

        chars = len(text)
        words = len(text.split())
        limit, unit = _resolve_limit(kind, config_getter)
        checks: List[Dict[str, Any]] = []

        def add(name: str, passed: bool, detail: str) -> None:
            checks.append({"name": name, "pass": bool(passed), "detail": detail})

        # 1. length
        if limit is None:
            add("length", True, "%d %s, no researched cap for this channel" % (chars, unit))
        elif unit == "words":
            add("length", words <= limit, "%d words (limit %d)" % (words, limit))
        else:
            add("length", chars <= limit, "%d chars (limit %d)" % (chars, limit))

        # 2. asks
        asks = ASK_RE.findall(text)
        ask_count = len(asks)
        if kind == "invite":
            add("asks", ask_count == 0, "%d ask signal(s); an invite note carries zero" % ask_count)
        elif kind == "first_message":
            add("asks", ask_count == 1, "%d ask signal(s); message 1 carries exactly one small ask" % ask_count)
        elif kind == "followup":
            add("asks", ask_count <= 1, "%d ask signal(s); one follow-up, at most one ask" % ask_count)
        else:
            add("asks", ask_count >= 1, "%d ask signal(s); one clear ask expected" % ask_count)

        # 3. links
        links = LINK_RE.findall(text)
        if kind in ("invite", "email"):
            add("links", not links, "%d link(s); none allowed in this channel's first touch" % len(links))
        else:
            add("links", True, "%d link(s); allowed but keep one at most" % len(links))

        # 4. opt-out where the channel needs one
        if kind in ("email", "text"):
            add("opt_out", bool(OPT_OUT_RE.search(text)), "plain opt-out line present" if OPT_OUT_RE.search(text) else "missing an opt-out line")
        else:
            add("opt_out", True, "not required on this channel")

        # 5. banned openers / AI tells
        lowered = text.lower()
        hits = [phrase for phrase in BANNED_OPENERS if phrase in lowered]
        add("banned_phrases", not hits, "clean" if not hits else "found: " + ", ".join(hits))

        # 6. typographic tells
        tells = [name for name, glyph in TYPO_TELLS.items() if glyph in text]
        add("typography", not tells, "clean" if not tells else "found: " + ", ".join(tells))

        failed = [check["name"] for check in checks if not check["pass"]]
        return _ok(
            {
                "kind": kind,
                "chars": chars,
                "words": words,
                "limit": limit,
                "limit_unit": unit,
                "checks": checks,
                "failed": failed,
                "verdict": "clean" if not failed else "fix",
                "next": None
                if not failed
                else "Fix %s, then run linkedin_humanize on the final text." % ", ".join(failed),
            }
        )
    except ValueError as exc:
        return _error(str(exc))
    except Exception as exc:
        return _error("message check failed: %s: %s" % (type(exc).__name__, exc))


TOOL_REGISTRY = [
    (_schemas.HUMANIZE["name"], _schemas.HUMANIZE, linkedin_humanize),
    (_schemas.MESSAGE_CHECK["name"], _schemas.MESSAGE_CHECK, linkedin_message_check),
]
