#!/usr/bin/env python3
import argparse
import datetime as dt
import plistlib
import sqlite3
from pathlib import Path

APPLE_EPOCH_OFFSET = 978307200


def local_midnight_unix_timestamp() -> int:
    """Return today's local midnight as a Unix timestamp."""
    now = dt.datetime.now().astimezone()
    midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
    return int(midnight.timestamp())


def decode_attributed_body(value: bytes) -> str:
    if value.startswith(b"bplist"):
        decoded = plistlib.loads(value)
        if isinstance(decoded, dict) and "NSAttributedString" in decoded:
            string_data = decoded["NSAttributedString"]
            if isinstance(string_data, dict):
                return string_data.get("NSString", "[No text]")
        return str(decoded)

    return value.decode("utf-8", errors="replace")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Decode attributedBody values from a copied macOS Messages database."
    )
    parser.add_argument(
        "database",
        nargs="?",
        default="/tmp/chat.db",
        help="Path to a copied chat.db file. Defaults to /tmp/chat.db.",
    )
    parser.add_argument(
        "--today",
        action="store_true",
        help="Only print messages from today in the local timezone.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    database = Path(args.database).expanduser()

    if not database.exists():
        print(f"Database not found: {database}")
        return 1

    params: tuple[int, ...] = ()
    where_clause = "WHERE attributedBody IS NOT NULL"
    if args.today:
        where_clause += (
            " AND message.date / 1000000000 + ? >= ?"
        )
        params = (APPLE_EPOCH_OFFSET, local_midnight_unix_timestamp())

    query = f"""
    SELECT ROWID, attributedBody
    FROM message
    {where_clause}
    ORDER BY message.date ASC;
    """

    with sqlite3.connect(database) as conn:
        cursor = conn.execute(query, params)
        for rowid, attributed_body in cursor.fetchall():
            try:
                text = decode_attributed_body(attributed_body)
                print(f"Message ID: {rowid} - Decoded Text: {text}")
            except Exception as exc:
                print(f"Failed to decode Message ID: {rowid} - Error: {exc}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
