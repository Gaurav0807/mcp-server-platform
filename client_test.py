import asyncio
import os

from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport


async def main() -> None:
    transport = StreamableHttpTransport(
        os.environ.get("URL", "http://127.0.0.1:8001/mcp"),
        headers={"datautility-client-key": f"Bearer {os.environ.get('KEY', '')}"},
    )
    async with Client(transport) as client:
        calls = [
            ("analyze_file", {}),
            ("run_sql", {"query": "SELECT city, count(*) FROM data GROUP BY city"}),
            ("run_sql", {"query": "DROP TABLE data"}),
            ("convert_file", {"target_format": "json"}),
            ("mask_pii", {}),
        ]
        for name, args in calls:
            try:
                result = await client.call_tool(name, {"path": "/tmp/sample.csv", **args})
                print(name, "->", result.data)
            except Exception as error:
                print(name, "-> REFUSED:", error)


asyncio.run(main())
