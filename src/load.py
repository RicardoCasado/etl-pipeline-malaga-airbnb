
"""Load raw CSV datasets into PostgreSQL using psycopg COPY."""

import logging

import psycopg
from psycopg import sql

from src.config import get_database_config
from src.extract import get_csv_path, get_csv_columns


# Configure application logging.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


def load_dataset(dataset_name: str) -> None:
    """Replace a raw table with data from its source CSV."""

    logger.info("Starting ingestion: %s", dataset_name)

    try:
        csv_path = get_csv_path(dataset_name)
        csv_columns = get_csv_columns(dataset_name)

        # Connect to PostgreSQL and manage the transaction.
        with psycopg.connect(**get_database_config()) as conn:
            with conn.cursor() as cursor:

                # Validate source and destination schemas.
                cursor.execute(
                    """
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_schema = 'raw'
                      AND table_name = %s
                    ORDER BY ordinal_position
                    """,
                    (dataset_name,)
                )

                db_columns = [
                    row[0] for row in cursor.fetchall()
                ]

                if csv_columns != db_columns:
                    raise ValueError(
                        f"Schema mismatch for {dataset_name}:\n"
                        f"CSV columns: {csv_columns}\n"
                        f"Database columns: {db_columns}"
                    )

                # Remove the previous snapshot.
                truncate_query = sql.SQL(
                    "TRUNCATE TABLE {}"
                ).format(
                    sql.Identifier("raw", dataset_name)
                )

                cursor.execute(truncate_query)

                # Build the PostgreSQL COPY statement.
                copy_query = sql.SQL(
                    "COPY {} ({}) FROM STDIN "
                    "WITH (FORMAT CSV, HEADER TRUE)"
                ).format(
                    sql.Identifier("raw", dataset_name),
                    sql.SQL(", ").join(
                        sql.Identifier(col)
                        for col in csv_columns
                    )
                )

                # Stream the original CSV in 1 MiB chunks.
                with csv_path.open("rb") as file:
                    with cursor.copy(copy_query) as copy:
                        while chunk := file.read(1024 * 1024):
                            copy.write(chunk)

                # Count imported records.
                count_query = sql.SQL(
                    "SELECT COUNT(*) FROM {}"
                ).format(
                    sql.Identifier("raw", dataset_name)
                )

                cursor.execute(count_query)
                row_count = cursor.fetchone()[0]

        # The transaction has been committed successfully.
        logger.info(
            "Ingestion completed: raw.%s | %s rows",
            dataset_name,
            f"{row_count:,}"
        )

    except Exception:
        # Log the exception and preserve its traceback.
        # psycopg rolls back an uncommitted transaction.
        logger.exception(
            "Ingestion failed: %s",
            dataset_name
        )
        raise


if __name__ == "__main__":
    datasets = [
        "neighbourhoods",
        "listings",
        "reviews",
        "calendar",
    ]

    for dataset in datasets:
        load_dataset(dataset)
