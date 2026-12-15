from __future__ import annotations
import json, random, sqlite3, time, statistics
from pathlib import Path
from datetime import date, timedelta

ROOT = Path(__file__).resolve().parent

def load_settings():
    path = ROOT / "config" / "settings.json"
    with path.open(encoding="utf-8") as f:
        cfg = json.load(f)
    if not isinstance(cfg.get("record_count"), int) or cfg["record_count"] <= 0:
        raise ValueError("record_count must be a positive integer")
    if cfg.get("benchmark_repeats", 0) < 1:
        raise ValueError("benchmark_repeats must be at least 1")
    return cfg

def validate_records(records):
    required = {"order_id", "customer_id", "restaurant_id", "agent_id",
                "order_date", "order_value", "delivery_minutes", "status"}
    if not records:
        raise ValueError("Input records cannot be empty")
    for i, row in enumerate(records):
        missing = required - set(row)
        if missing:
            raise ValueError(f"Row {i} missing columns: {sorted(missing)}")
        if row["order_id"] is None:
            raise ValueError(f"Row {i}: order_id cannot be null")
        if row["order_value"] is None or float(row["order_value"]) < 0:
            raise ValueError(f"Row {i}: order_value must be non-negative")
        if row["delivery_minutes"] is not None and int(row["delivery_minutes"]) < 0:
            raise ValueError(f"Row {i}: delivery_minutes must be non-negative")
        if not row["order_date"] or not row["status"]:
            raise ValueError(f"Row {i}: order_date and status are required")
    ids = [r["order_id"] for r in records]
    if len(ids) != len(set(ids)):
        raise ValueError("order_id values must be unique")

def make_data(n, seed=42):
    rng = random.Random(seed)
    cities = ["Hyderabad", "Vijayawada", "Vizag", "Warangal", "Guntur"]
    types = ["South Indian", "North Indian", "Fast Food", "Cafe"]
    statuses = ["Delivered", "Cancelled", "Preparing", "Out for delivery"]
    customers = [(i, f"Customer_{i:05d}", rng.choice(cities)) for i in range(1, max(500, n//5)+1)]
    restaurants = [(i, f"Restaurant_{i:04d}", rng.choice(types), rng.choice(cities)) for i in range(1, max(100, n//30)+1)]
    agents = [(i, f"Agent_{i:04d}", rng.choice(cities)) for i in range(1, max(150, n//20)+1)]
    start = date(2025, 1, 1)
    orders = []
    for i in range(1, n+1):
        orders.append((i, rng.randint(1, len(customers)), rng.randint(1, len(restaurants)),
                       rng.randint(1, len(agents)), (start + timedelta(days=rng.randrange(365))).isoformat(),
                       round(rng.uniform(90, 1800), 2), rng.randint(12, 95), rng.choice(statuses)))
    return customers, restaurants, agents, orders

def create_database(db_path, n, seed=42, indexes=True):
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    customers, restaurants, agents, orders = make_data(n, seed)
    conn = sqlite3.connect(db_path)
    try:
        schema = (ROOT / "sql" / "schema.sql").read_text(encoding="utf-8")
        conn.executescript(schema)
        conn.executemany("INSERT INTO customers VALUES (?, ?, ?)", customers)
        conn.executemany("INSERT INTO restaurants VALUES (?, ?, ?, ?)", restaurants)
        conn.executemany("INSERT INTO delivery_agents VALUES (?, ?, ?)", agents)
        conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?, ?)", orders)
        if indexes:
            conn.executescript("""
                CREATE INDEX idx_orders_customer ON orders(customer_id);
                CREATE INDEX idx_orders_restaurant ON orders(restaurant_id);
                CREATE INDEX idx_orders_agent ON orders(agent_id);
                CREATE INDEX idx_orders_date_status ON orders(order_date, status);
            """)
        conn.commit()
    finally:
        conn.close()
    return {"customers": len(customers), "restaurants": len(restaurants),
            "delivery_agents": len(agents), "orders": len(orders)}

QUERIES = {
    "inner_join": """
        SELECT o.order_id, c.customer_name, r.restaurant_name, o.order_value
        FROM orders o INNER JOIN customers c ON c.customer_id=o.customer_id
        INNER JOIN restaurants r ON r.restaurant_id=o.restaurant_id
    """,
    "left_join": """
        SELECT c.customer_id, c.customer_name, COUNT(o.order_id) order_count,
               COALESCE(SUM(o.order_value),0) total_spend
        FROM customers c LEFT JOIN orders o ON o.customer_id=c.customer_id
        GROUP BY c.customer_id,c.customer_name
    """,
    "right_join_equivalent": """
        SELECT o.order_id,r.restaurant_id,r.restaurant_name
        FROM restaurants r LEFT JOIN orders o ON o.restaurant_id=r.restaurant_id
    """,
    "full_outer_equivalent": """
        SELECT c.customer_id,c.customer_name,o.order_id,o.order_value
        FROM customers c LEFT JOIN orders o ON o.customer_id=c.customer_id
        UNION ALL
        SELECT c.customer_id,c.customer_name,o.order_id,o.order_value
        FROM orders o LEFT JOIN customers c ON c.customer_id=o.customer_id
        WHERE c.customer_id IS NULL
    """,
    "multi_table_aggregation": """
        SELECT r.city,r.restaurant_type,o.status,COUNT(*) order_count,
               ROUND(SUM(o.order_value),2) revenue,
               ROUND(AVG(o.delivery_minutes),2) avg_delivery_minutes
        FROM orders o INNER JOIN restaurants r ON r.restaurant_id=o.restaurant_id
        LEFT JOIN delivery_agents a ON a.agent_id=o.agent_id
        GROUP BY r.city,r.restaurant_type,o.status
        ORDER BY revenue DESC
    """
}

def benchmark(db_path, repeats=5):
    conn = sqlite3.connect(db_path)
    results = {}
    try:
        for name, query in QUERIES.items():
            durations, row_counts = [], []
            for _ in range(repeats):
                t0 = time.perf_counter()
                rows = conn.execute(query).fetchall()
                durations.append(time.perf_counter() - t0)
                row_counts.append(len(rows))
            results[name] = {"median_seconds": round(statistics.median(durations), 6),
                             "min_seconds": round(min(durations), 6),
                             "rows_returned": row_counts[-1]}
        plan = conn.execute("EXPLAIN QUERY PLAN " + QUERIES["left_join"]).fetchall()
        results["left_join_query_plan"] = [str(x) for x in plan]
    finally:
        conn.close()
    return results

def run():
    cfg = load_settings()
    db_path = ROOT / cfg["database_path"]
    t0 = time.perf_counter()
    counts = create_database(db_path, cfg["record_count"], cfg["random_seed"], cfg["create_indexes"])
    build_seconds = time.perf_counter() - t0
    timings = benchmark(db_path, cfg["benchmark_repeats"])
    report = {"record_counts": counts, "database_build_seconds": round(build_seconds, 6),
              "benchmark_repeats": cfg["benchmark_repeats"], "join_benchmarks": timings,
              "note": "Synthetic SQLite benchmark; timings depend on hardware, cache and SQLite version."}
    out = ROOT / "outputs" / "run_report.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return report

if __name__ == "__main__":
    run()
