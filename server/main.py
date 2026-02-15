"""
FastMCP Server - Main entry point.

This server exposes demo tools (calculator, text processing, datetime utilities)
over Streamable HTTP transport with API key authentication for Azure deployment.
"""

import os
import uvicorn
from dotenv import load_dotenv
from fastmcp import FastMCP

from server.tools.calculator import register_calculator_tools
from server.tools.text_tools import register_text_tools
from server.tools.datetime_tools import register_datetime_tools
from server.auth import APIKeyAuthMiddleware

# Load environment variables
load_dotenv()

# Create the FastMCP server
mcp = FastMCP(
    name="Azure MCP Demo Server",
    instructions=(
        "This is a demo MCP server deployed on Azure App Service. "
        "It provides calculator, text processing, and datetime tools. "
        "Use the appropriate tool based on the user's request."
    ),
)

# Register all tool groups
register_calculator_tools(mcp)
register_text_tools(mcp)
register_datetime_tools(mcp)


# ---------------------------------------------------------------------------
# Resources – expose some read-only data as MCP resources
# ---------------------------------------------------------------------------

@mcp.resource("info://server/status")
def server_status() -> dict:
    """Return the current server status and metadata."""
    return {
        "status": "running",
        "server_name": "Azure MCP Demo Server",
        "version": "1.0.0",
        "tools_registered": len(mcp._tool_manager._tools) if hasattr(mcp, '_tool_manager') else "unknown",
        "transport": "streamable-http",
    }


# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------

@mcp.prompt()
def summarize_text(text: str) -> str:
    """Create a prompt that asks the LLM to summarize the given text."""
    return f"Please summarize the following text concisely:\n\n{text}"


@mcp.prompt()
def explain_code(code: str, language: str = "python") -> str:
    """Create a prompt that asks the LLM to explain code."""
    return f"Please explain the following {language} code in detail:\n\n```{language}\n{code}\n```"


# ---------------------------------------------------------------------------
# App factory – create ASGI app with auth middleware
# ---------------------------------------------------------------------------

def create_app():
    """Create the ASGI application with middleware."""
    # Get the Starlette app from FastMCP using streamable-http transport
    app = mcp.http_app(
        path="/mcp",
        transport="streamable-http",
    )

    # Add API key authentication middleware
    app.add_middleware(APIKeyAuthMiddleware)

    return app


app = create_app()


if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    print(f"Starting MCP server on {host}:{port}")
    print(f"MCP endpoint: http://{host}:{port}/mcp")
    print(f"Health check: http://{host}:{port}/health")
    uvicorn.run(app, host=host, port=port)
