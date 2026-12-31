from pathlib import Path
from typing import Any

import duckdb
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from datautility.mcp.helpers import validate_request_auth    # new import


def register(mcp: FastMCP, get_state) -> None:
    @mcp.tool #Turns the function into an MCP tool
    def analyze_file(path:str) -> dict[str,Any]:
        """Profile a CSV file: row count, column names, types and null percentage.
        Use this when the user wants to understand what is in a data file.
        The path must be the full path to a .csv file.
        """
        validate_request_auth(get_state()["settings"])

        file = Path(path)
        if file.suffix.lower() != ".csv" or not file.is_file():
            raise ToolError("Provide the path of an existing .csv file")

        with duckdb.connect() as db:
            db.read_csv(str(file)).create("data")
            rows = db.execute("select count(*) from data").fetchone()[0]
            columns = db.execute("SELECT column_name, column_type, null_percentage FROM (SUMMARIZE data)").fetchall()

        return {
            "rows":rows,
            "columns":[
                {"name":name, "type": kind, "null_percent": float(nulls)}
                for name,kind,nulls in columns
            ],
        }
