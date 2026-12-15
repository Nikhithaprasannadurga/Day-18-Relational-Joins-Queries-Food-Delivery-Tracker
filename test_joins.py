import sqlite3, pytest
from food_delivery_joins import validate_records, create_database, benchmark, QUERIES

def valid_row(order_id=1):
    return {"order_id": order_id, "customer_id": 1, "restaurant_id": 1,
            "agent_id": 1, "order_date": "2025-01-01", "order_value": 100,
            "delivery_minutes": 20, "status": "Delivered"}

def test_validation_accepts_valid():
    validate_records([valid_row()])

def test_validation_rejects_empty():
    with pytest.raises(ValueError): validate_records([])

def test_validation_rejects_duplicate_ids():
    with pytest.raises(ValueError): validate_records([valid_row(), valid_row()])

def test_validation_rejects_negative_value():
    row = valid_row(); row["order_value"] = -1
    with pytest.raises(ValueError): validate_records([row])

def test_validation_rejects_missing_column():
    row = valid_row(); del row["status"]
    with pytest.raises(ValueError): validate_records([row])

def test_join_queries_execute(tmp_path):
    db = tmp_path / "test.db"
    create_database(db, 300, 7, True)
    con = sqlite3.connect(db)
    try:
        for query in QUERIES.values():
            con.execute(query).fetchall()
    finally:
        con.close()

def test_inner_join_returns_all_valid_orders(tmp_path):
    db = tmp_path / "test.db"
    counts = create_database(db, 300, 7, True)
    con = sqlite3.connect(db)
    try:
        count = con.execute(QUERIES["inner_join"]).fetchall()
        assert len(count) == counts["orders"]
    finally:
        con.close()

def test_left_join_retains_all_customers(tmp_path):
    db = tmp_path / "test.db"
    counts = create_database(db, 300, 7, True)
    con = sqlite3.connect(db)
    try:
        rows = con.execute(QUERIES["left_join"]).fetchall()
        assert len(rows) == counts["customers"]
    finally:
        con.close()

def test_benchmark_reports_all_joins(tmp_path):
    db = tmp_path / "test.db"
    create_database(db, 200, 7, True)
    result = benchmark(db, 1)
    assert "inner_join" in result and "full_outer_equivalent" in result
