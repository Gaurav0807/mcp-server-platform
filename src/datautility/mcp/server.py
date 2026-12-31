from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import JSONResponse

from datautility.mcp.config import MCPSettings
from datautility.mcp.tools.analyze_file import register as register_analyze_file
from datautility.mcp.tools.convert_file import register as register_convert_file
from datautility.mcp.tools.mask_pii import register as register_mask_pii
from datautility.mcp.tools.run_sql import register as register_run_sql

settings = MCPSettings()
mcp = FastMCP(name=settings.SERVER_NAME)
def get_state() -> dict:
    return {"settings": settings}

register_analyze_file(mcp, get_state)
register_run_sql(mcp, get_state)
register_convert_file(mcp, get_state)
register_mask_pii(mcp, get_state)



@mcp.custom_route("/health", methods=["GET"])
async def health(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ready"})



def main() -> None:
    mcp.run(
        transport="streamable-http",
        host=settings.HOST,
        port=settings.PORT,
        stateless_http=True,
    )