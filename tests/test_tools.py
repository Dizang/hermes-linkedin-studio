"""Contract tests for the two linkedin-studio tools.

Loads tools.py by path so the analyser and the runtime import the same module,
and exercises the handler contract: happy path, validation errors, config
defaults, and the fail-closed channel rules.
"""

import importlib.util
import json
import sys
import unittest
from pathlib import Path

PLUGIN_DIR = Path(__file__).resolve().parents[1]

_spec = importlib.util.spec_from_file_location(
    "linkedin_studio_tools", PLUGIN_DIR / "tools.py",
    submodule_search_locations=[str(PLUGIN_DIR)],
)
tools = importlib.util.module_from_spec(_spec)
sys.modules["linkedin_studio_tools"] = tools  # so the module's relative import resolves
_spec.loader.exec_module(tools)


def call(handler, **kwargs):
    getter = kwargs.pop("config_getter", None)
    return json.loads(handler(kwargs, config_getter=getter))


SLOP = (
    "In today's fast-paced world, I'm thrilled to share that we're leveraging AI to delve into "
    "a seamless hiring workflow. It's not just a tool, it's a game-changer. The result? 3x faster. "
    "Here is what I learned: automate the boring stuff, keep humans in the loop, and iterate fast."
)

INVITE_OK = (
    "Your 2025 talk on idempotency keys in ledger writes changed how we think about retry design. "
    "I recruit backend engineers for payments teams."
)

INVITE_LONG = "x" * 201


class HumanizeTests(unittest.TestCase):
    def test_happy_path_shape(self):
        out = call(tools.linkedin_humanize, text=SLOP)
        self.assertTrue(out["ok"])
        self.assertEqual(len(out["panel"]), 5)
        self.assertIn(out["verdict"], {"PASS", "REVIEW", "FLAGGED"})
        self.assertIsInstance(out["cleaned"], str)
        self.assertGreater(out["words"], 10)

    def test_artefacts_are_stripped(self):
        out = call(tools.linkedin_humanize, text="A seamless game-changer \u2014 really\u2026")
        self.assertTrue(out["ok"])
        self.assertGreaterEqual(out["artefacts_removed"], 1)
        self.assertNotIn("\u2014", out["cleaned"])

    def test_empty_text_is_an_error_not_a_crash(self):
        out = call(tools.linkedin_humanize, text="   ")
        self.assertFalse(out["ok"])
        self.assertIn("non-empty", out["error"]["message"])

    def test_short_copy_is_reported_as_a_cap(self):
        out = call(tools.linkedin_humanize, text=INVITE_OK)
        self.assertTrue(out["ok"])
        self.assertTrue(out["short_copy"])
        if out["verdict"] != "PASS":
            self.assertIn("short-copy cap", out["reading"])

    def test_compare_reports_a_delta(self):
        out = call(tools.linkedin_humanize, text=INVITE_OK, compare_text=SLOP)
        self.assertTrue(out["ok"])
        self.assertIn("compare", out)
        self.assertIn("delta", out["compare"])


class MessageCheckTests(unittest.TestCase):
    def test_clean_invite_passes(self):
        out = call(tools.linkedin_message_check, text=INVITE_OK, kind="invite")
        self.assertTrue(out["ok"])
        self.assertEqual(out["failed"], [])
        self.assertEqual(out["verdict"], "clean")
        self.assertLessEqual(out["chars"], 200)

    def test_over_long_invite_fails_on_length(self):
        out = call(tools.linkedin_message_check, text=INVITE_LONG, kind="invite")
        self.assertIn("length", out["failed"])
        self.assertEqual(out["verdict"], "fix")

    def test_invite_carrying_an_ask_fails(self):
        out = call(tools.linkedin_message_check, text=INVITE_OK + " Worth a quick call?", kind="invite")
        self.assertIn("asks", out["failed"])

    def test_first_message_needs_exactly_one_ask(self):
        none_out = call(tools.linkedin_message_check, text="Sharing the brief now.", kind="first_message")
        self.assertIn("asks", none_out["failed"])
        two_out = call(
            tools.linkedin_message_check,
            text="Worth a call? Or want the brief?", kind="first_message",
        )
        self.assertIn("asks", two_out["failed"])

    def test_email_without_opt_out_fails(self):
        out = call(tools.linkedin_message_check, text="We are hiring a backend engineer in Berlin. Interested?", kind="email")
        self.assertIn("opt_out", out["failed"])

    def test_email_with_opt_out_passes_that_check(self):
        out = call(
            tools.linkedin_message_check,
            text="We are hiring a backend engineer in Berlin. Interested? Reply stop and I won't write again.",
            kind="email",
        )
        self.assertNotIn("opt_out", out["failed"])

    def test_banned_opener_is_caught(self):
        out = call(
            tools.linkedin_message_check,
            text="I hope this message finds you well. We are hiring a backend engineer in Berlin.",
            kind="first_message",
        )
        self.assertIn("banned_phrases", out["failed"])

    def test_typographic_tells_are_caught(self):
        out = call(tools.linkedin_message_check, text="Short note \u2014 with an em dash, ask? yes", kind="followup")
        self.assertIn("typography", out["failed"])

    def test_unknown_kind_is_rejected(self):
        out = call(tools.linkedin_message_check, text="hello", kind="carrier-pigeon")
        self.assertFalse(out["ok"])

    def test_config_raises_the_invite_limit(self):
        long_note = "y" * 250
        strict = call(tools.linkedin_message_check, text=long_note, kind="invite")
        self.assertIn("length", strict["failed"])
        raised = call(
            tools.linkedin_message_check, text=long_note, kind="invite",
            config_getter=lambda key, default: 300 if key == "invite_char_limit" else default,
        )
        self.assertNotIn("length", raised["failed"])

    def test_post_has_no_invented_cap(self):
        out = call(tools.linkedin_message_check, text="A post about hiring.", kind="post")
        self.assertTrue(out["ok"])
        self.assertIsNone(out["limit"])


if __name__ == "__main__":
    unittest.main()
