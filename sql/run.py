import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).parent


def print_table(cursor):
    columns = [column[0] for column in cursor.description]
    rows = cursor.fetchall()
    table = [columns] + [[str(value) for value in row] for row in rows]
    widths = [max(len(row[i]) for row in table) for i in range(len(columns))]
    for number, row in enumerate(table):
        print(" | ".join(value.ljust(width) for value, width in zip(row, widths)))
        if number == 0:
            print("-+-".join("-" * width for width in widths))
    print(f"({len(rows)} rows)")


def main():
    if len(sys.argv) != 2:
        print("Usage: python sql/run.py sql/exercises.sql")
        return

    connection = sqlite3.connect(":memory:")
    connection.executescript((HERE / "practice_data.sql").read_text(encoding="utf-8"))

    script = Path(sys.argv[1]).read_text(encoding="utf-8")
    count = 0
    for chunk in script.split(";"):
        statement = chunk.strip()
        code_lines = [
            line for line in statement.splitlines()
            if line.strip() and not line.strip().startswith("--")
        ]
        if not code_lines:
            continue
        count += 1
        print(f"\n=== Query {count} ===")
        print(statement)
        print_table(connection.execute(statement))


main()