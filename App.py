import os

from chat import ask
from database import DB_PATH, create_db


def main():
    if not os.path.exists(DB_PATH):
        create_db()
    history = []
    print("Ask a question (type 'exit' to quit).")
    while (question := input("\nYou: ").strip()).lower() != "exit":
        if not question:
            continue
        try:
            sql, columns, rows = ask(question, history)
            print(f"SQL: {sql}\n{' | '.join(columns)}")
            for row in rows:
                print(" | ".join(map(str, row)))
        except Exception as error:
            print(f"Could not answer: {error}")


if __name__ == "__main__":
    main()
