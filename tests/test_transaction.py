
import pytest
import psycopg

from src.config import get_database_config

from uuid import uuid4
from psycopg import sql
from src import load


def test_transaction_rollback():
    """Verify that failed transactions preserve previous data."""

    with psycopg.connect(**get_database_config()) as conn:

        # Create an isolated temporary table.
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TEMP TABLE test_rollback (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL
                )
            """)

            cursor.execute("""
                INSERT INTO test_rollback (id, name)
                VALUES (1, 'Original record')
            """)

        # Commit the initial record.
        conn.commit()

        # Simulate a failed transaction.
        with pytest.raises(psycopg.errors.UniqueViolation):
            with conn.transaction():
                with conn.cursor() as cursor:

                    # This insertion is initially valid.
                    cursor.execute("""
                        INSERT INTO test_rollback (id, name)
                        VALUES (2, 'New record')
                    """)

                    # Duplicate primary key: triggers an error.
                    cursor.execute("""
                        INSERT INTO test_rollback (id, name)
                        VALUES (1, 'Duplicate record')
                    """)

        # Verify that the original record was preserved
        # and the new record was rolled back.
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT id, name
                FROM test_rollback
                ORDER BY id
            """)

            rows = cursor.fetchall()

        assert rows == [(1, "Original record")]





def test_load_dataset_preserves_snapshot_if_copy_fails(tmp_path, monkeypatch):
    dataset_name = f"test_rollback_{uuid4().hex}"
    table = sql.Identifier("raw", dataset_name)

    csv_path = tmp_path / "invalid.csv"
    csv_path.write_text(
        "id,name\n2,Valid row\ninvalid,Invalid integer\n",
        encoding="utf-8",
    )

    monkeypatch.setattr(load, "get_csv_path", lambda name: csv_path)
    monkeypatch.setattr(load, "get_csv_columns", lambda name: ["id", "name"])

    with psycopg.connect(**get_database_config(), autocommit=True) as conn:
        conn.execute(
            sql.SQL("CREATE TABLE {} (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
            .format(table)
        )

        try:
            conn.execute(
                sql.SQL("INSERT INTO {} (id, name) VALUES (%s, %s)").format(table),
                (1, "Original record"),
            )

            with pytest.raises(psycopg.errors.InvalidTextRepresentation):
                load.load_dataset(dataset_name)

            rows = conn.execute(
                sql.SQL("SELECT id, name FROM {} ORDER BY id").format(table)
            ).fetchall()

            assert rows == [(1, "Original record")]
        finally:
            conn.execute(sql.SQL("DROP TABLE {}").format(table))
            