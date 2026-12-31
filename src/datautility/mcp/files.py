from pathlib import Path

import duckdb
from fastmcp.exceptions import ToolError

MAX_FILE_BYTES = 10 * 1024 * 1024
FORMATS = {".csv": "csv", ".json": "json", ".parquet": "parquet"}


def load_table(db: duckdb.DuckDBPyConnection, path: str) -> Path:
    """Load a CSV, JSON or Parquet file into an in-memory table called data."""
    file = Path(path)
    kind = FORMATS.get(file.suffix.lower())
    if kind is None or not file.is_file():
        raise ToolError("Provide the path of an existing .csv, .json or .parquet file")
    if file.stat().st_size > MAX_FILE_BYTES:
        raise ToolError("File is larger than 10 MB")
    getattr(db, f"read_{kind}")(str(file)).create("data")
    return file


def write_table(db: duckdb.DuckDBPyConnection, target: Path) -> None:
    """Write the data table to a new file. Never overwrites."""
    if target.exists():
        raise ToolError(f"Output file already exists: {target}")
    safe_path = str(target).replace("'", "''")
    db.execute(f"COPY data TO '{safe_path}' (FORMAT {FORMATS[target.suffix.lower()]})")
