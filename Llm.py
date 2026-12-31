import os

import anthropic
from dotenv import load_dotenv

load_dotenv()

SYSTEM = """You turn questions into one SQLite SELECT query.
Reply with only the SQL: no explanation, no markdown.
Use the conversation history to resolve follow-ups.

Schema:
{schema}"""


def generate_sql(question, schema, history):
    client = anthropic.Anthropic()
    messages = history + [{"role": "user", "content": question}]
    response = client.messages.create(
        model=os.getenv("MODEL", "claude-sonnet-5-6"),
        max_tokens=2000,
        system=SYSTEM.format(schema=schema),
        messages=messages,
    )
    text = "".join(b.text for b in response.content if b.type == "text")
    return text.replace("```sql", "").replace("```", "").strip()
