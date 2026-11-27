"""Evaluate the rule-based translator on a fixed question set.

Reports exact-match SQL accuracy and execution accuracy (results match),
the two standard text-to-SQL metrics.
"""
from text_to_sql import build_db, parse

CASES = [
    ("How many employees are there?", "SELECT COUNT(*) FROM employees"),
    ("count employees in engineering", "SELECT COUNT(*) FROM employees WHERE department = 'engineering'"),
    ("average salary by department", "SELECT department, ROUND(AVG(salary), 2) FROM employees GROUP BY department ORDER BY 2 DESC"),
    ("who is the highest paid employee?", "SELECT name, salary FROM employees ORDER BY salary DESC LIMIT 1"),
    ("lowest paid employee", "SELECT name, salary FROM employees ORDER BY salary ASC LIMIT 1"),
    ("employees with salary above 8000", "SELECT name, salary FROM employees WHERE salary > 8000 ORDER BY salary DESC"),
    ("who has the most experience", "SELECT name, years_exp FROM employees ORDER BY years_exp DESC LIMIT 1"),
    ("average salary in data", "SELECT ROUND(AVG(salary), 2) FROM employees WHERE department = 'data'"),
    ("what is the average salary?", "SELECT ROUND(AVG(salary), 2) FROM employees"),
    ("list employees in sales", "SELECT name, salary, years_exp FROM employees WHERE department = 'sales' ORDER BY salary DESC"),
    ("show all employees", "SELECT name, department, salary FROM employees ORDER BY id"),
    ("total payroll", "SELECT SUM(salary) FROM employees"),
    # unsupported -> expected None
    ("who joined most recently?", None),
    ("average salary last year", None),
]


def main():
    conn = build_db()
    exact = exec_ok = supported = 0
    print(f"{'question':38} {'exact':6} {'exec':5} generated SQL")
    print("-" * 100)
    for q, expected in CASES:
        sql = parse(q)
        em = sql == expected
        ex = None
        if expected is None:
            ex = sql is None
        else:
            supported += 1
            if sql is not None:
                try:
                    ex = conn.execute(sql).fetchall() == conn.execute(expected).fetchall()
                except Exception:
                    ex = False
        exact += bool(em)
        exec_ok += bool(ex)
        print(f"{q:38} {str(em):6} {str(bool(ex)):5} {sql}")
    print("-" * 100)
    n = len(CASES)
    print(f"\nExact-match accuracy:  {exact}/{n} = {exact/n:.1%}")
    print(f"Execution accuracy:    {exec_ok}/{n} = {exec_ok/n:.1%}")
    print(f"Coverage (supported):  {supported}/{n} cases expect SQL; "
          f"{sum(1 for _, e in CASES if e is None)}/{n} are intentionally out of scope")


if __name__ == "__main__":
    main()
