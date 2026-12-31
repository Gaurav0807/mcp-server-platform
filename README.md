# MCP Server Platform

A remote MCP server that gives AI agents tools for working with data files. Built with FastMCP and DuckDB.

## Tools

| Tool | Does |
|---|---|
| `analyze_file` | Row count, columns, types and null percentage of a CSV file |
| `run_sql` | Run one read-only SQL query on a CSV, JSON or Parquet file |
| `convert_file` | Convert between CSV, JSON and Parquet |
| `mask_pii` | Create a copy with personal data masked |

## Run locally

```bash
export DATAUTILITY_MCP_SERVER_KEY=<choose-a-key>
uv run python -m datautility.mcp
```

The server listens on `http://127.0.0.1:8001/mcp`, with a health check at `/health`. Tool calls need the header `datautility-client-key: Bearer <key>`.

## Roadmap

- Docker image
- AWS ECS Fargate behind a load balancer, with Terraform
- S3 file upload, rate limiting, monitoring
- GitHub Actions and load testing
