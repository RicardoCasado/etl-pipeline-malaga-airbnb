# Database credentials and project paths


import os
from pathlib import Path

from dotenv import load_dotenv


# Locate the project root independently of the working directory.
# In this case parents[1] is etl-pipeline-malaga-airbnb/src
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load local environment variables from .env.
load_dotenv(PROJECT_ROOT / ".env")


# Storing the environment variable in a dictionary 
def get_database_config() -> dict:
    """Return PostgreSQL connection parameters."""

    config = {
        "host": os.getenv("POSTGRES_HOST", "localhost"),
        "port": int(os.getenv("POSTGRES_PORT", "5432")),
        "dbname": os.getenv("POSTGRES_DB"),
        "user": os.getenv("POSTGRES_USER"),
        "password": os.getenv("POSTGRES_PASSWORD"),
    }

    # Ensure required connection settings are provided.
    required = ("dbname", "user", "password")

    missing = [
        key for key in required
        if not config[key]
    ]

    if missing:
        raise ValueError(
            f"Missing database configuration: {', '.join(missing)}"
        )

    return config
