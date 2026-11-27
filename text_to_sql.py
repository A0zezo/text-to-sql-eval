"""Rule-based natural-language-to-SQL translator over a fixed employees schema.

This is intentionally NOT an LLM wrapper: it demonstrates the classic
pattern-matching baseline that LLM-based text-to-SQL systems are evaluated
against. It covers a small, well-defined question grammar.
"""
import re
import sqlite3

COLUMNS = "(id, name, department, salary, years_exp)"

ROWS = [
    (1, "Sara", "engineering", 9500, 5),
    (2, "Omar", "engineering", 8200, 3),
    (3, "Laila", "engineering", 12100, 8),
    (4, "Mona", "data", 11000, 6),
    (5, "Karim", "data", 7800, 2),
    (6, "Nour", "data", 8900, 4),
    (7, "Hany", "sales", 6400, 3),
    (8, "Dina", "sales", 7100, 5),
    (9, "Adel", "sales", 5900, 1),
    (10, "Rana", "hr", 6200, 4),
    (11, "Tarek", "hr", 6800, 7),
    (12, "Salma", "hr", 5400, 2),
]


def build_db():
    conn = sqlite3.connect(":memory:")
    conn.execute(f"CREATE TABLE employees {COLUMNS}")
    conn.executemany(f"INSERT INTO employees VALUES (?,?,?,?,?)", ROWS)
    return conn


def parse(question: str):
    """Translate a supported question into SQL, or return None."""
    q = question.strip().lower().rstrip("?")
    dept = None
    m = re.search(r"\b(engineering|data|sales|hr)\b", q)
    if m:
        dept = m.group(1)

    if re.search(r"average (salary|salaries) (by|per) department", q):
        return "SELECT department, ROUND(AVG(salary), 2) FROM employees GROUP BY department ORDER BY 2 DESC"
    if re.search(r"(count|how many) employees", q):
        if dept:
            return f"SELECT COUNT(*) FROM employees WHERE department = '{dept}'"
        return "SELECT COUNT(*) FROM employees"
    if re.search(r"(highest|top) paid", q):
        return "SELECT name, salary FROM employees ORDER BY salary DESC LIMIT 1"
    if re.search(r"lowest paid", q):
        return "SELECT name, salary FROM employees ORDER BY salary ASC LIMIT 1"
    m = re.search(r"salary (above|over|greater than) (\d+)", q)
    if m:
        return f"SELECT name, salary FROM employees WHERE salary > {m.group(2)} ORDER BY salary DESC"
    if re.search(r"most experience|highest years", q):
        return "SELECT name, years_exp FROM employees ORDER BY years_exp DESC LIMIT 1"
    if re.search(r"average salary", q):
        if dept:
            return f"SELECT ROUND(AVG(salary), 2) FROM employees WHERE department = '{dept}'"
        return "SELECT ROUND(AVG(salary), 2) FROM employees"
    if re.search(r"(list|show) (all )?employees", q):
        if dept:
            return f"SELECT name, salary, years_exp FROM employees WHERE department = '{dept}' ORDER BY salary DESC"
        return "SELECT name, department, salary FROM employees ORDER BY id"
    if re.search(r"total (salary|payroll)", q):
        return "SELECT SUM(salary) FROM employees"
    return None


def answer(conn, question: str):
    sql = parse(question)
    if sql is None:
        return None, None
    return sql, conn.execute(sql).fetchall()
