from typing import Literal

import duckdb
from fastmcp import FastMCP

from datautility.mcp.files import load_table, write_table
from datautility.mcp.helpers import validate_request_auth


def register(mcp: FastMCP, get_state) -> None:
    @mcp.tool
    def convert_file(path: str, target_format: Literal["csv", "json", "parquet"]) -> dict[str, str]:
        """Convert a data file to CSV, JSON or Parquet.
        Use this only when the user wants the file in a different format.
        The path must be a full path. A new file is created next to the original.
        """
        validate_request_auth(get_state()["settings"])

        with duckdb.connect() as db:
            file = load_table(db, path)
            target = file.with_name(f"{file.stem}_converted.{target_format}")
            write_table(db, target)

        return {"output_path": str(target)}
