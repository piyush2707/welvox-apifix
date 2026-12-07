import openai


def ask(q):
    r = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": q}],
    )
    return r["choices"][0]["message"]["content"]
