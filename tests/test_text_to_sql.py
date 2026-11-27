from text_to_sql import build_db, parse, answer


def test_count_all():
    conn = build_db()
    sql, rows = answer(conn, "how many employees?")
    assert rows == [(12,)]


def test_avg_by_department():
    conn = build_db()
    sql, rows = answer(conn, "average salary by department")
    assert rows[0][0] == "engineering"  # highest avg: (9500+8200+12100)/3
    assert sql.startswith("SELECT department")


def test_highest_paid():
    conn = build_db()
    _, rows = answer(conn, "highest paid employee")
    assert rows == [("Laila", 12100)]


def test_salary_threshold():
    conn = build_db()
    _, rows = answer(conn, "employees with salary above 10000")
    assert [r[0] for r in rows] == ["Laila", "Mona"]


def test_unsupported_returns_none():
    assert parse("who joined most recently?") is None


def test_dept_scoped_count():
    conn = build_db()
    _, rows = answer(conn, "count employees in hr")
    assert rows == [(3,)]
