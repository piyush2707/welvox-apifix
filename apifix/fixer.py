"""Ask the LLM for a minimal fix of one file, given only the rule + findings."""
import os

from anthropic import Anthropic

PROMPT = """You migrate Python code to a new SDK version.
Rule: replace `{old}` with `{new}`.
Notes: {notes}

Rewrite the FILE below so every deprecated call is migrated. Rules:
- Make the smallest change possible. Do not refactor or reformat unrelated code.
- Add any needed import and client creation once, at module level.
- Return ONLY the full updated file, no explanation, no markdown fences.

FILE ({name}):
{source}
"""


def fix_file(source, name, rule, model=None):
    client = Anthropic()
    msg = client.messages.create(
        model=model or os.getenv("APIFIX_MODEL", "claude-sonnet-4-6"),
        max_tokens=4000,
        messages=[
            {
                "role": "user",
                "content": PROMPT.format(
                    old=rule["old_call"],
                    new=rule["new_call"],
                    notes=rule["notes"],
                    name=name,
                    source=source,
                ),
            }
        ],
    )
    text = msg.content[0].text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0]
    return text + "\n"
