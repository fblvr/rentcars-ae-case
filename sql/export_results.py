"""Export and validate analytical queries for Challenge 2."""

import os
import duckdb
import pandas as pd

REPO_ROOT = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
DBT_DIR = os.path.join(REPO_ROOT, "dbt")
DB_PATH = "rentcars.duckdb"
OUTPUT_DIR = os.path.join(REPO_ROOT, "sql")

QUERIES = {
    "q1_funnel_conversion": os.path.join(OUTPUT_DIR, "q1.sql"),
    "q2_top_partners": os.path.join(OUTPUT_DIR, "q2.sql"),
    "q3_ltv_cohort": os.path.join(OUTPUT_DIR, "q3.sql"),
    "q4_bot_sessions": os.path.join(OUTPUT_DIR, "q4.sql"),
    "q5_cancellation_outliers": os.path.join(OUTPUT_DIR, "q5.sql"),
}


def run_export_and_tdd():
    # Change working directory to dbt so views with external_location ('../challenges/data/...') resolve cleanly
    os.chdir(DBT_DIR)
    assert os.path.exists(DB_PATH), f"Database not found at {DB_PATH}"
    con = duckdb.connect(DB_PATH, read_only=True)

    results = {}
    print("=== EXECUTING QUERIES AND EXPORTING CSVS ===")
    for key, sql_file in QUERIES.items():
        with open(sql_file, "r", encoding="utf-8") as f:
            query = f.read()

        df = con.execute(query).fetchdf()
        out_path = os.path.join(OUTPUT_DIR, f"{key}.csv")
        df.to_csv(out_path, index=False)
        results[key] = df
        print(f"[{key}] -> Exported {len(df)} rows to {out_path}")

    print("\n=== RUNNING TDD ASSERTIONS ===")

    # Q1 Assertions
    q1 = results["q1_funnel_conversion"]
    assert len(q1) <= 1000, f"Q1 exceeded 1000 rows: {len(q1)}"
    assert (q1["sessions_with_booking"] <= q1["total_sessions"]).all(), "Q1: booking > sessions"
    assert q1["pct_session_to_search"].between(0, 100).all(), "Q1: pct_session_to_search out of bounds"
    assert q1["pct_session_to_booking"].between(0, 100).all(), "Q1: pct_session_to_booking out of bounds"
    print("✅ Q1 TDD assertions passed.")

    # Q2 Assertions
    q2 = results["q2_top_partners"]
    assert len(q2) == 10, f"Q2 must have exactly 10 rows, got {len(q2)}"
    assert (q2["total_revenue"] > 0).all(), "Q2: total_revenue must be > 0"
    assert (q2["total_bookings"] > 0).all(), "Q2: total_bookings must be > 0"
    assert (q2["total_revenue"].is_monotonic_decreasing), "Q2: revenue must be ordered descending"
    print("✅ Q2 TDD assertions passed.")

    # Q3 Assertions
    q3 = results["q3_ltv_cohort"]
    assert len(q3) == 6, f"Q3 must have 6 cohorts, got {len(q3)}"
    assert (q3["cohort_users"] > 0).all(), "Q3: cohort_users must be > 0"
    assert (q3["ltv_per_user"] >= 0).all(), "Q3: ltv_per_user must be >= 0"
    assert q3["pct_converted"].between(0, 100).all(), "Q3: pct_converted out of bounds"
    print("✅ Q3 TDD assertions passed.")

    # Q4 Assertions
    q4 = results["q4_bot_sessions"]
    assert len(q4) <= 1000, f"Q4 exceeded 1000 rows: {len(q4)}"
    assert (q4["max_searches_in_5min"] > 50).all(), "Q4: all rows must have > 50 searches in 5min"
    print("✅ Q4 TDD assertions passed.")

    # Q5 Assertions
    q5 = results["q5_cancellation_outliers"]
    assert len(q5) <= 1000, f"Q5 exceeded 1000 rows: {len(q5)}"
    assert q5["cancellation_rate"].between(0, 100).all(), "Q5: cancellation_rate out of bounds"
    outliers = q5[q5["outlier_flag"] == "OUTLIER"]
    assert len(outliers) > 0, "Q5: expected at least one statistical outlier (>2 sigma)"
    assert (outliers["z_score"] > 2.0).all(), "Q5: outliers must have z_score > 2.0"
    normals = q5[q5["outlier_flag"] == "NORMAL"]
    assert (normals["z_score"] <= 2.0).all(), "Q5: normal rows must have z_score <= 2.0"
    print("✅ Q5 TDD assertions passed.")

    print("\nALL 5 ANALYTICAL QUERIES COMPLETED AND FULLY VALIDATED!")


if __name__ == "__main__":
    run_export_and_tdd()
