
import csv

import psycopg
from psycopg import sql

from src.config import get_database_config
from src.extract import DATASETS, get_csv_path


def count_csv_rows(dataset_name: str) -> int:
    """Count source CSV records, excluding the header."""

    csv_path = get_csv_path(dataset_name)

    with csv_path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:

        reader = csv.reader(file)
        next(reader, None)  # Skip header

        return sum(1 for row in reader)


def count_db_rows(cursor, dataset_name: str) -> int:
    """Count records in a PostgreSQL raw table."""

    #sql.SQL() define a SQL query template and sql.Identifier() represents SQL identifiers such as table or schema
    query = sql.SQL("SELECT COUNT(*) FROM {}").format(
        sql.Identifier("raw", dataset_name)
    )

    cursor.execute(query)

    return cursor.fetchone()[0]


def validate_row_counts() -> None:
    """Compare CSV and PostgreSQL row counts."""

    with psycopg.connect(**get_database_config()) as conn:
        with conn.cursor() as cursor:

            for dataset_name in DATASETS:

                source_count = count_csv_rows(dataset_name)
                target_count = count_db_rows(
                    cursor, dataset_name
                )

                if source_count != target_count:
                    raise ValueError(
                        f"Row-count mismatch for {dataset_name}: "
                        f"CSV={source_count:,}, "
                        f"PostgreSQL={target_count:,}"
                    )

                print(
                    f"PASS | {dataset_name}: "
                    f"{source_count:,} rows"
                )


if __name__ == "__main__":
    validate_row_counts()
