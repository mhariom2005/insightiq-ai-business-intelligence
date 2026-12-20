import pytest
from insightiq.sql.guard import SQLGuard, SQLValidationError

def test_select_allowed_and_limited():
    sql = SQLGuard({"sales"}, max_rows=50).validate("SELECT region FROM sales")
    assert "LIMIT 50" in sql.upper()

def test_unknown_table_rejected():
    with pytest.raises(SQLValidationError):
        SQLGuard({"sales"}).validate("SELECT * FROM secrets")

def test_write_query_rejected():
    with pytest.raises(SQLValidationError):
        SQLGuard({"sales"}).validate("DELETE FROM sales")

def test_multiple_statements_rejected():
    with pytest.raises(SQLValidationError):
        SQLGuard({"sales"}).validate("SELECT * FROM sales; DROP TABLE sales")
