"""linkedin-studio: a recruiter LinkedIn desk as a Hermes plugin.

Ships two local tools (a humanizer gate and a message-shape checker) plus the
`linkedin-studio` skill. Nothing in this plugin touches the network, sends a
message, or stores candidate data.
"""
from functools import partial
from pathlib import Path

from . import tools as _tools

__all__ = ["register"]
__version__ = "1.0.0"

_BASE = Path(__file__).resolve().parent
_SKILL = _BASE / "skills" / "linkedin-studio" / "SKILL.md"


def register(ctx) -> None:
    """Register the two tools and the bundled skill."""
    get_config = getattr(ctx, "get_config", None)
    config_getter = get_config if callable(get_config) else None

    for name, schema, handler in _tools.TOOL_REGISTRY:
        bound = partial(handler, config_getter=config_getter) if config_getter else handler
        ctx.register_tool(
            name=name,
            toolset="linkedin_studio",
            schema=schema,
            handler=bound,
            description=schema["description"],
        )

    ctx.register_skill(
        "linkedin-studio",
        _SKILL,
        description="Recruiter LinkedIn desk for roles, sourcing, DMs, posts",
    )
