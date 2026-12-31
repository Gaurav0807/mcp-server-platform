from typing import Any

import duckdb
from fastmcp import FastMCP

from datautility.mcp.files import load_table, write_table
from datautility.mcp.helpers import validate_request_auth

NAME_HINTS = ("name", "email", "phone", "mobile", "address", "card")
VALUE_PATTERNS = (
    r"[^@\s]+@[^@\s]+\.[^@\s]+",  # email
    r"\+?[\d\s()-]{10,19}",       # phone or card number
)


def _quote(column: str) -> str:
    return '"' + column.replace('"', '""') + '"'


def _is_pii(db: duckdb.DuckDBPyConnection, column: str) -> bool:
    if any(hint in column.lower() for hint in NAME_HINTS):
        return True
    for pattern in VALUE_PATTERNS:
        share = db.execute(
            f"SELECT avg(regexp_full_match({_quote(column)}::VARCHAR, ?)::INT) FROM data",
            [pattern],
        ).fetchone()[0]
        if share is not None and share > 0.5:
            return True
    return False


def register(mcp: FastMCP, get_state) -> None:
    @mcp.tool
    def mask_pii(path: str) -> dict[str, Any]:
        """Hide personal data (names, emails, phones, addresses, card numbers) in a file.
        Use this when the user wants to share a file safely or remove private data.
        The path must be a full path. A masked copy is created; the original is unchanged.
        Detection is rule-based and can miss some personal data.
        """
        validate_request_auth(get_state()["settings"])

        with duckdb.connect() as db:
            file = load_table(db, path)
            columns = [row[0] for row in db.execute("DESCRIBE data").fetchall()]
            masked = [column for column in columns if _is_pii(db, column)]
            for column in masked:
                quoted = _quote(column)
                db.execute(f"ALTER TABLE data ALTER {quoted} TYPE VARCHAR")
                db.execute(f"UPDATE data SET {quoted} = '***' WHERE {quoted} IS NOT NULL")
            target = file.with_name(f"{file.stem}_masked{file.suffix.lower()}")
            write_table(db, target)

        return {"output_path": str(target), "masked_columns": masked}
