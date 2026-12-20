from __future__ import annotations
import sqlglot
from sqlglot import exp

class SQLValidationError(ValueError):
    pass

_FORBIDDEN_NAMES = ("Insert", "Update", "Delete", "Create", "Drop", "Alter",
                   "Command", "Copy", "Attach", "Detach", "Pragma", "Transaction",
                   "Grant", "Revoke", "Merge", "TruncateTable", "LoadData")
FORBIDDEN = tuple(getattr(exp, name) for name in _FORBIDDEN_NAMES if hasattr(exp, name))
# DuckDB table functions can read arbitrary local files or execute nested SQL.
BLOCKED_FUNCTIONS = {"read_csv", "read_csv_auto", "read_parquet", "read_json",
                     "read_json_auto", "read_text", "read_blob", "parquet_scan",
                     "json_scan", "glob", "query", "query_table", "sqlite_scan",
                     "postgres_scan", "mysql_scan", "httpfs", "iceberg_scan"}

class SQLGuard:
    """AST-based SELECT-only guard. Defense in depth, not a substitute for DB isolation."""
    def __init__(self, allowed_tables: set[str], max_rows: int = 1000):
        self.allowed_tables = {t.lower() for t in allowed_tables}
        self.max_rows = max_rows

    def validate(self, sql: str) -> str:
        if not sql or not sql.strip():
            raise SQLValidationError("SQL is empty")
        try:
            statements = sqlglot.parse(sql, read="duckdb")
        except sqlglot.errors.ParseError as exc:
            raise SQLValidationError(f"SQL could not be parsed: {exc}") from exc
        if len(statements) != 1 or statements[0] is None:
            raise SQLValidationError("Only one SQL statement is allowed")
        tree = statements[0]
        if not isinstance(tree, (exp.Select, exp.Union, exp.Subquery)):
            raise SQLValidationError("Only read-only SELECT queries are allowed")
        for node in tree.walk():
            if isinstance(node, FORBIDDEN):
                raise SQLValidationError(f"Forbidden SQL operation: {type(node).__name__}")
            if isinstance(node, exp.Table) and not isinstance(node.this, exp.Identifier):
                raise SQLValidationError("Table-valued functions are not allowed")
            if isinstance(node, exp.Func):
                function_name = (node.name or node.sql_name()).lower()
                if function_name in BLOCKED_FUNCTIONS:
                    raise SQLValidationError(f"External or dynamic function is not allowed: {function_name}")
        cte_names = {cte.alias_or_name.lower() for cte in tree.find_all(exp.CTE)}
        referenced = {t.name.lower() for t in tree.find_all(exp.Table)}
        unknown = referenced - self.allowed_tables - cte_names
        if unknown:
            raise SQLValidationError(f"Query references tables outside this dataset: {', '.join(sorted(unknown))}")
        # Enforce a top-level result cap. Existing smaller limits are preserved.
        limit_owner = tree if isinstance(tree, (exp.Select, exp.Union)) else None
        if limit_owner is not None:
            limit = limit_owner.args.get("limit")
            if limit is None:
                limit_owner.limit(self.max_rows)
            else:
                try:
                    value = int(limit.expression.this)
                    if value > self.max_rows:
                        limit.set("expression", exp.Literal.number(self.max_rows))
                except (AttributeError, TypeError, ValueError):
                    raise SQLValidationError("LIMIT must be a numeric literal")
        return tree.sql(dialect="duckdb")
