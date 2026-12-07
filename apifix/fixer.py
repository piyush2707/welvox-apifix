"""Ask the LLM to rewrite one block of code (or a whole file) for a new SDK."""
import os

from anthropic import Anthropic

BLOCK_PROMPT = """You migrate one block of Python code to a new SDK version.
Rules to apply:
{rules}

Rewrite the BLOCK so every deprecated call is migrated. Requirements:
- A module-level variable `client = OpenAI()` already exists. Use it. Do NOT add imports and do NOT create the client.
- Also update the code in this block that reads the response (for example dict indexing becomes attribute access).
- Make the smallest change possible. Keep indentation, comments, names and formatting exactly as they are everywhere else.
- Return ONLY the rewritten block, no explanation, no markdown fences.

BLOCK:
{block}"""

FILE_PROMPT = """You migrate Python code to a new SDK version.
Rule: replace `{old}` with `{new}`.
Notes: {notes}

Rewrite the FILE below so every deprecated call is migrated. Rules:
- Make the smallest change possible. Do not refactor or reformat unrelated code.
- Add any needed import and client creation once, at module level.
- Return ONLY the full updated file, no explanation, no markdown fences.

FILE ({name}):
{source}
"""


def _ask(prompt, model=None):
    client = Anthropic()
    msg = client.messages.create(
        model=model or os.getenv("APIFIX_MODEL", "claude-sonnet-4-6"),
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}],
    )
    text = msg.content[0].text.strip("\n")
    if text.lstrip().startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0]
    return text.rstrip("\n") + "\n"


def fix_block(block, rules, model=None):
    rule_text = "\n".join(
        f"- replace `{r['old_call']}` with `{r['new_call']}`. Notes: {r['notes']}"
        for r in rules
    )
    return _ask(BLOCK_PROMPT.format(rules=rule_text, block=block), model)


def fix_file(source, name, rule, model=None):
    return _ask(
        FILE_PROMPT.format(
            old=rule["old_call"],
            new=rule["new_call"],
            notes=rule["notes"],
            name=name,
            source=source,
        ),
        model,
    )
