import hmac

from fastmcp.exceptions import ToolError
from fastmcp.server.dependencies import get_http_headers
from datautility.mcp.config import MCPSettings


def validate_request_auth(settings: MCPSettings) -> None:
    headers = get_http_headers(include_all=True)
    client_key = headers.get("datautility-client-key","")
    expected = f"Bearer {settings.SERVER_KEY}"
    if not hmac.compare_digest(client_key.encode(),expected.encode()):
        raise ToolError("Invalid or missing client key")

    origin = headers.get("origin")
    if origin and origin not in settings.ALLOWED_ORIGINS:
        raise ToolError("Origin not allowed")