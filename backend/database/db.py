import os
from pathlib import Path
import os

if os.name == "nt":
    pg_bin = r"C:\Program Files\PostgreSQL\17\bin"

    os.environ["PATH"] = (
        pg_bin + os.pathsep + os.environ["PATH"]
    )

    os.environ["PSYCOPG_IMPL"] = "python"

import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv


env_path = Path(__file__).resolve().parents[1] / ".env"

load_dotenv(env_path)


def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        row_factory=dict_row,
        connect_timeout=10
    )


def get_leave_balance(employee_id: str):

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    employee_id,
                    total_leaves,
                    used_leaves,
                    remaining_leaves
                FROM leave_balances
                WHERE employee_id = %s
                """,
                (employee_id,)
            )

            return cursor.fetchone()