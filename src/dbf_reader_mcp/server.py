import os
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from dbfread import DBF
from fastmcp import FastMCP

mcp = FastMCP("dbf-reader")


def _validate_path(file_path: str) -> str:
    path = os.path.abspath(file_path)
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    if not path.lower().endswith(".dbf"):
        raise ValueError(f"File must have a .dbf extension: {path}")
    return path


def _to_json_safe(value: Any) -> Any:
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, bytes):
        try:
            return value.decode("utf-8", errors="replace")
        except Exception:
            return value.hex()
    return value


def _serialize_record(record: dict) -> dict:
    return {k: _to_json_safe(v) for k, v in record.items()}


@mcp.tool()
def describe_dbf(file_path: str) -> dict:
    """Return full metadata for a DBF file: version, dates, record count, and field definitions."""
    path = _validate_path(file_path)
    table = DBF(path)
    fields = [
        {
            "name": f.name,
            "type": f.type,
            "length": f.length,
            "decimal_count": getattr(f, "decimal_count", None),
        }
        for f in table.fields
    ]
    return {
        "file": path,
        "dbversion": table.dbversion,
        "last_updated": table.date.isoformat() if table.date else None,
        "record_count": len(table),
        "header_length": table.header.headerlen,
        "record_length": table.header.recordlen,
        "encoding": table.encoding,
        "fields": fields,
    }


@mcp.tool()
def list_fields(file_path: str) -> list[dict]:
    """Return field definitions (name, type, length) from the DBF header."""
    path = _validate_path(file_path)
    table = DBF(path, encoding="cp1252")
    return [
        {
            "name": f.name,
            "type": f.type,
            "length": f.length,
            "decimal_count": getattr(f, "decimal_count", None),
        }
        for f in table.fields
    ]


@mcp.tool()
def get_record_count(file_path: str, include_deleted: bool = False) -> dict:
    """Return the total number of records in the DBF file."""
    path = _validate_path(file_path)
    table = DBF(path)
    active = len(table)
    deleted = sum(1 for _ in table._iter_records(b"*"))
    return {
        "file": path,
        "active_records": active,
        "deleted_records": deleted,
        "total_records": active + deleted if include_deleted else active,
        "include_deleted": include_deleted,
    }


@mcp.tool()
def read_records(
    file_path: str,
    limit: int | None = None,
    offset: int = 0,
) -> list[dict]:
    """
    Read records from a DBF file with optional pagination.

    Args:
        file_path: Path to the .dbf file.
        limit: Maximum number of records to return. Returns all if not specified.
        offset: Number of records to skip from the start.
    """
    path = _validate_path(file_path)
    table = DBF(path, recfactory=dict)

    results = []
    for i, record in enumerate(table):
        if i < offset:
            continue
        if limit is not None and len(results) >= limit:
            break
        results.append(_serialize_record(record))

    return results


@mcp.tool()
def read_deleted_records(file_path: str) -> list[dict]:
    """Return all soft-deleted records from the DBF file."""
    path = _validate_path(file_path)
    table = DBF(path, recfactory=dict)
    return [_serialize_record(dict(r)) for r in table._iter_records(b"*")]


def main():
    mcp.run()


if __name__ == "__main__":
    main()
