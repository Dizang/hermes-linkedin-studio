"""JSON schemas for the two linkedin-studio tools."""

HUMANIZE = {
    "name": "linkedin_humanize",
    "description": (
        "Run the local LinkedIn humanizer gate on a draft: strips machine artefacts, flags structural tells, "
        "and scores the cleaned text on burstiness, specificity, slop density, fingerprint and voice. "
        "Returns the cleaned text plus the panel. Notes under four sentences cannot reach PASS (the burstiness "
        "check floors at 50) and are reported as a short-copy cap instead of a failure. Runs offline."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "text": {"type": "string", "description": "The draft to clean and score."},
            "compare_text": {
                "type": "string",
                "description": "Optional earlier version, to report the before/after score delta.",
            },
        },
        "required": ["text"],
    },
}

MESSAGE_CHECK = {
    "name": "linkedin_message_check",
    "description": (
        "Check a drafted LinkedIn message against its channel rules before showing it: character/word limit, "
        "number of asks, links, banned opener and AI-tell phrases, opt-out line where the channel requires one, "
        "and typographic tells. Returns a per-check pass/fail list. Sends nothing."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "text": {"type": "string", "description": "The drafted message."},
            "kind": {
                "type": "string",
                "enum": ["invite", "first_message", "followup", "inmail", "email", "text", "post"],
                "description": (
                    "invite = connection note (zero asks, under 200 chars); first_message = after accept "
                    "(one small ask); followup = one +4d note (zero or one ask); inmail/email/text/post = "
                    "longer channels with their own limits."
                ),
            },
        },
        "required": ["text"],
    },
}
