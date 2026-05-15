# dbf-reader-mcp

MCP server for reading dBASE DBF files. Exposes five tools for inspecting and querying `.dbf` files over stdio transport.

## Tools

| Tool | Description |
|---|---|
| `describe_dbf` | Full file metadata: version, dates, encoding, record count, field definitions |
| `list_fields` | Field definitions only (name, type, length, decimal_count) |
| `get_record_count` | Active and deleted record counts |
| `read_records` | Read records with optional `limit` and `offset` pagination |
| `read_deleted_records` | Return all soft-deleted records |

## Install

```bash
git clone <repo>
cd dbf_reader_mcp
uv venv && uv pip install -e .
```

## Run (standalone test)

```bash
.venv/bin/dbf-reader-mcp
```

The server reads JSON-RPC from stdin and writes to stdout.

## Claude Desktop config

Add to `~/.config/Claude/claude_desktop_config.json` (Linux) or `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS):

```json
{
  "mcpServers": {
    "dbf-reader": {
      "command": "uv",
      "args": [
        "run",
        "--project",
        "/absolute/path/to/dbf_reader_mcp",
        "dbf-reader-mcp"
      ]
    }
  }
}
```

Or using the venv directly:

```json
{
  "mcpServers": {
    "dbf-reader": {
      "command": "/absolute/path/to/dbf_reader_mcp/.venv/bin/dbf-reader-mcp"
    }
  }
}
```

## Cursor config

Add to `.cursor/mcp.json` in your workspace or `~/.cursor/mcp.json` globally:

```json
{
  "mcpServers": {
    "dbf-reader": {
      "command": "/absolute/path/to/dbf_reader_mcp/.venv/bin/dbf-reader-mcp"
    }
  }
}
```

## Supported formats

- dBASE III / IV
- FoxBASE+
- Visual FoxPro (via dbfread)

All field types supported by `dbfread` are handled, including memo fields (FPT/DBT). Dates are serialized as ISO 8601 strings, Decimals as floats.
