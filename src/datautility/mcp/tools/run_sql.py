import threading
from typing import Any

import duckdb
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from datautility.mcp.files import load_table
from datautility.mcp.helpers import validate_request_auth

MAX_ROWS = 100
TIMEOUT_SECONDS = 5


def register(mcp: FastMCP, get_state) -> None:
    @mcp.tool
    def run_sql(path: str, query: str) -> dict[str, Any]:
        """Answer a question about a data file by running one SQL SELECT query.
        Use this for filtering, counting, grouping or sorting the rows.
        The file is available as a table named data. The path must be a full path
        to a .csv, .json or .parquet file. At most 100 rows are returned.
        """
        validate_request_auth(get_state()["settings"])

        with duckdb.connect() as db:
            load_table(db, path)
            # From here on, SQL cannot touch other files or the network.
            db.execute("SET enable_external_access = false")
            db.execute("SET memory_limit = '256MB'")
            db.execute("SET lock_configuration = true")

            timer = threading.Timer(TIMEOUT_SECONDS, db.interrupt)
            timer.start()
            try:
                statements = db.extract_statements(query)
                if len(statements) != 1 or statements[0].type != duckdb.StatementType.SELECT:
                    raise ToolError("Only a single SELECT query is allowed")
                result = db.execute(statements[0])
                columns = [column[0] for column in result.description]
                rows = result.fetchmany(MAX_ROWS + 1)
            except duckdb.Error as error:
                raise ToolError(f"Query failed: {error}") from error
            finally:
                timer.cancel()

        return {
            "columns": columns,
            "rows": [list(row) for row in rows[:MAX_ROWS]],
            "truncated": len(rows) > MAX_ROWS,
        }
