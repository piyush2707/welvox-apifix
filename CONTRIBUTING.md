# Contributing to apifix

Thanks for helping. The easiest way to contribute is a new rule pack.

## Add a rule pack

1. Fork this repo and create a new file in `rules/`, for example `rules/stripe_v2.json`.
2. Add one JSON object per breaking change:

```json
{
  "id": "openai-embedding",
  "sdk": "openai",
  "old_call": "openai.Embedding.create",
  "new_call": "client.embeddings.create",
  "notes": "Use `client = OpenAI()`. Response is an object: response.data[0].embedding."
}
```

- `id`: a unique name for the rule
- `sdk`: the SDK it belongs to
- `old_call`: the exact dotted call to find
- `new_call`: what it becomes
- `notes`: migration hints the LLM uses to write the fix

3. Put the objects inside one JSON list `[ ... ]`.

## Test your rules

Add a small Python file to `samples/` that uses the old call, then run:

```bash
pip install -r requirements.txt
python -m apifix.cli scan samples --rules rules/your_file.json
```

The output should list your old call with its line number.

## Open a pull request

- Keep one SDK per PR
- Include a link to the official migration guide in the PR description
- Explain what changed and why

## Other ways to help

- Report a bug or a wrong fix by opening an issue
- Improve the docs
- Test apifix on a repo and share the result

## Code style

- Python 3.11
- Keep changes small and focused
- Do not commit API keys or tokens

Made by Welvox.
