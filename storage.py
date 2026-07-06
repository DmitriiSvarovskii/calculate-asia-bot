import sqlite3
from decimal import Decimal
from pathlib import Path

from core import Rates


class RateStorage:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path

    def initialize(self) -> None:
        with sqlite3.connect(self.database_path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS user_rates (
                    user_id INTEGER PRIMARY KEY,
                    usd_rub TEXT NOT NULL,
                    usd_idr TEXT NOT NULL,
                    cny_rub TEXT NOT NULL
                )
                """
            )

    def get(self, user_id: int) -> Rates:
        with sqlite3.connect(self.database_path) as connection:
            row = connection.execute(
                """
                SELECT usd_rub, usd_idr, cny_rub
                FROM user_rates
                WHERE user_id = ?
                """,
                (user_id,),
            ).fetchone()

        if row is None:
            return Rates()
        return Rates(*(Decimal(value) for value in row))

    def save(self, user_id: int, rates: Rates) -> None:
        with sqlite3.connect(self.database_path) as connection:
            connection.execute(
                """
                INSERT INTO user_rates (user_id, usd_rub, usd_idr, cny_rub)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    usd_rub = excluded.usd_rub,
                    usd_idr = excluded.usd_idr,
                    cny_rub = excluded.cny_rub
                """,
                (
                    user_id,
                    str(rates.usd_rub),
                    str(rates.usd_idr),
                    str(rates.cny_rub),
                ),
            )
