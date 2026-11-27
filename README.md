# text-to-sql-eval

A rule-based natural-language-to-SQL baseline over a fixed `employees` schema, with a small evaluation harness reporting the two standard text-to-SQL metrics: exact-match accuracy and execution accuracy.

This is the classic pattern-matching baseline that LLM-based text-to-SQL systems are measured against. It covers a small, explicit question grammar (counts, averages, top-N, thresholds, per-department filters) and returns `None` for anything outside it.

## Files
- `text_to_sql.py` - in-memory SQLite database (12 rows), rule-based `parse()`, `answer()` helper
- `eval.py` - 14-question evaluation set (2 intentionally out of scope), prints per-question results and aggregate metrics
- `tests/` - 6 pytest cases

## Quickstart
```
python eval.py        # run the evaluation
pytest tests -q       # run the tests
```

## Real output (from `python eval.py` on this machine)

```
question                               exact  exec  generated SQL
----------------------------------------------------------------------------------------------------
How many employees are there?          True   True  SELECT COUNT(*) FROM employees
count employees in engineering         True   True  SELECT COUNT(*) FROM employees WHERE department = 'engineering'
average salary by department           True   True  SELECT department, ROUND(AVG(salary), 2) FROM employees GROUP BY department ORDER BY 2 DESC
who is the highest paid employee?      True   True  SELECT name, salary FROM employees ORDER BY salary DESC LIMIT 1
lowest paid employee                   True   True  SELECT name, salary FROM employees ORDER BY salary ASC LIMIT 1
employees with salary above 8000       True   True  SELECT name, salary FROM employees WHERE salary > 8000 ORDER BY salary DESC
who has the most experience            True   True  SELECT name, years_exp FROM employees ORDER BY years_exp DESC LIMIT 1
average salary in data                 True   True  SELECT ROUND(AVG(salary), 2) FROM employees WHERE department = 'data'
what is the average salary?            True   True  SELECT ROUND(AVG(salary), 2) FROM employees
list employees in sales                True   True  SELECT name, salary, years_exp FROM employees WHERE department = 'sales' ORDER BY salary DESC
show all employees                     True   True  SELECT name, department, salary FROM employees ORDER BY id
total payroll                          True   True  SELECT SUM(salary) FROM employees
who joined most recently?              True   True  None
average salary last year               False  False SELECT ROUND(AVG(salary), 2) FROM employees
----------------------------------------------------------------------------------------------------

Exact-match accuracy:  13/14 = 92.9%
Execution accuracy:    13/14 = 92.9%
Coverage (supported):  12/14 cases expect SQL; 2/14 are intentionally out of scope
```

## Limits
- Synthetic 12-row dataset; the grammar covers about a dozen question shapes.
- The one failing case is instructive: "average salary last year" silently degrades to a plain average because the parser ignores the unsupported time filter. A real system must detect and reject this instead of answering the wrong question.
- No LLM is involved. This is the baseline an LLM approach has to beat, plus the eval harness you would reuse to measure it.
