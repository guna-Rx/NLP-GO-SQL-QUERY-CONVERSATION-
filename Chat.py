from database import get_schema, run_query
from llm import generate_sql


def ask(question, history):
    """Return (sql, columns, rows). Retries once if the SQL fails."""
    schema = get_schema()
    sql = generate_sql(question, schema, history)
    try:
        columns, rows = run_query(sql)
    except Exception as error:
        retry = f"{question}\nThis SQL failed: {sql}\nError: {error}\nFix it."
        sql = generate_sql(retry, schema, history)
        columns, rows = run_query(sql)
    history += [{"role": "user", "content": question},
                {"role": "assistant", "content": sql}]
    del history[:-10]
    return sql, columns, rows
