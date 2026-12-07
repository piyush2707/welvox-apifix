# apifix

**An agent that finds deprecated SDK calls in your code and opens a pull request with the fix.**

Made by Welvox · Built by Piyush · [LinkedIn](https://www.linkedin.com/in/piyush2707)

---

## The problem

SDKs ship breaking changes. Developers find out when production breaks, then spend hours reading migration guides and fixing the same pattern across many files.

## The idea

apifix does that work for you:

1. **Detects** the deprecated calls in your repo
2. **Fixes** them with an LLM
3. **Verifies** the fix before touching anything
4. **Opens a PR** so a human reviews and merges

---

## Highlights

- **Precise detection.** Uses Python's AST, not regex and not an LLM, so scanning is fast, free, and doesn't guess.
- **LLM only where it helps.** The model writes the fix, but never decides what to fix.
- **Safety checks before any change.** A patch is rejected if it has a syntax error or still contains the old call.
- **Human stays in control.** apifix only opens a PR on a new branch. It never pushes to your main branch.
- **Rules are plain JSON.** Adding a new breaking change takes a few lines, with no code needed.
- **Runs from GitHub Actions.** No local setup required, and it works from a phone browser.

---

## How it works

```
rules file  ->  AST scanner  ->  LLM fixer  ->  validator  ->  PR bot
(what broke)    (where it is)    (the patch)    (is it safe)   (human review)
```

| Step | File | What it does |
|------|------|--------------|
| Rules | `rules/openai_v1.json` | Describes each breaking change |
| Scan | `apifix/scanner.py` | Finds the old calls using the AST |
| Fix | `apifix/fixer.py` | Asks the LLM for a minimal patch |
| Validate | `apifix/validator.py` | Checks syntax and that the old call is gone, then can run tests |
| PR | `apifix/pr_bot.py` | Opens a pull request with the changes |
| CLI | `apifix/cli.py` | Ties it together: `scan` and `fix` |

---

## Current status (MVP)

| Part | Status |
|------|--------|
| Scanner | Working, tested on a real GitHub repo through Actions |
| Validator | Working, tested |
| PR bot | Tested with a mocked GitHub; not yet run against live GitHub |
| LLM fixer | Written; not yet tested with a live API key |

This is an early MVP. Please treat the fixer's output as a suggestion and review every PR.

**Supported today:** Python only, and one SDK: OpenAI v0 to v1 (`ChatCompletion`, `Completion`, `Embedding`).

---

## Quick start (GitHub Actions, no local setup)

1. **Fork** the Python repo you want to fix (always try it on your own fork first).
2. In this repo, add two secrets under **Settings → Secrets and variables → Actions**:
   - `APIFIX_GH_TOKEN`: a fine-grained token with **Contents** and **Pull requests** read/write access to your fork
   - `ANTHROPIC_API_KEY`: needed only for the fix step
3. Go to **Actions → apifix run on repo → Run workflow**.
4. Enter your fork as `owner/name`.
5. Leave **scan_only** ticked for a free scan, or untick it to fix and open a PR.

---

## Run locally

```bash
pip install -r requirements.txt

# Scan only (free, no LLM)
python -m apifix.cli scan path/to/repo

# Fix (needs a key)
export ANTHROPIC_API_KEY="your-key"
python -m apifix.cli fix path/to/repo --tests

# Open a PR for the changed files (needs a token)
export GITHUB_TOKEN="your-token"
python -m apifix.pr_bot owner/repo path/to/repo
```

Try it on the included example: `python -m apifix.cli scan samples`

---

## Add your own rule

Each rule is one JSON object in `rules/`:

```json
{
  "id": "openai-embedding",
  "sdk": "openai",
  "old_call": "openai.Embedding.create",
  "new_call": "client.embeddings.create",
  "notes": "Use `client = OpenAI()`. Response is an object: response.data[0].embedding."
}
```

- `old_call`: the exact dotted call to find
- `new_call`: what it becomes
- `notes`: migration hints the LLM uses to write the fix

Pass your own file with `--rules path/to/rules.json`.

---

## Known limits

- Python only
- The scanner matches full dotted calls such as `openai.ChatCompletion.create`. Aliased imports (for example `from openai import ChatCompletion`) are not detected yet.
- The fixer rewrites a whole file rather than patching only the matched lines
- Rules are written by hand, with no automatic changelog monitoring
- Tests run only if `pytest` is available in the target repo

---

## Roadmap

- [ ] Test the fixer on 10 to 15 real repos and publish the results
- [ ] Patch only the matched lines and show a diff
- [ ] Detect aliased imports
- [ ] More SDK rule packs from contributors
- [ ] More languages
- [ ] Automatic detection of new breaking changes

---

## Contributing

Rule packs are the easiest way to help. Add a JSON file in `rules/` for an SDK you know, test it with `scan`, and open a PR.

## License

MIT

---

Made by Welvox · Built by Piyush · [LinkedIn](https://www.linkedin.com/in/piyush2707)
