"""
MCP Client - Connect to the remote MCP server deployed on Azure App Service.

Usage:
    python -m client.client
    
Set these environment variables (or create a .env file in the project root):
    MCP_SERVER_URL  - e.g. https://your-app.azurewebsites.net/mcp
    MCP_API_KEY     - the API key configured on the server
"""

import asyncio
import os
import json
from dotenv import load_dotenv
from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport

load_dotenv()


async def main():
    # ── Configuration ───────────────────────────────────────────
    server_url = os.getenv("MCP_SERVER_URL", "http://localhost:8000/mcp")
    api_key = os.getenv("MCP_API_KEY", "")

    print(f"Connecting to MCP server at: {server_url}")
    print("-" * 60)

    # ── Set up transport with authentication ────────────────────
    headers = {}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    transport = StreamableHttpTransport(
        url=server_url,
        headers=headers,
    )

    # ── Connect and interact ────────────────────────────────────
    async with Client(transport=transport) as client:
        # 1. List available tools
        print("\n📦 Available Tools:")
        tools = await client.list_tools()
        for tool in tools:
            print(f"  • {tool.name}: {tool.description}")

        # 2. List available resources
        print("\n📄 Available Resources:")
        resources = await client.list_resources()
        for resource in resources:
            print(f"  • {resource.uri}: {resource.name}")

        # 3. List available prompts
        print("\n💬 Available Prompts:")
        prompts = await client.list_prompts()
        for prompt in prompts:
            print(f"  • {prompt.name}: {prompt.description}")

        print("\n" + "=" * 60)
        print("🧪 Running Demo Tool Calls...")
        print("=" * 60)

        # ── Demo: Calculator ────────────────────────────────────
        print("\n🔢 Calculator Demo:")

        result = await client.call_tool("add", {"a": 42, "b": 58})
        print(f"  add(42, 58) = {result}")

        result = await client.call_tool("multiply", {"a": 7, "b": 6})
        print(f"  multiply(7, 6) = {result}")

        result = await client.call_tool("sqrt", {"number": 144})
        print(f"  sqrt(144) = {result}")

        # ── Demo: Text Tools ───────────────────────────────────
        print("\n📝 Text Tools Demo:")

        sample_text = "Hello World! This is a demo of the MCP server. Contact us at admin@example.com or visit https://example.com."
        result = await client.call_tool("word_count", {"text": sample_text})
        print(f"  word_count: {result}")

        result = await client.call_tool("extract_emails", {"text": sample_text})
        print(f"  extract_emails: {result}")

        result = await client.call_tool("extract_urls", {"text": sample_text})
        print(f"  extract_urls: {result}")

        result = await client.call_tool("hash_text", {"text": "hello", "algorithm": "sha256"})
        print(f"  hash_text('hello', sha256): {result}")

        # ── Demo: DateTime Tools ───────────────────────────────
        print("\n🕐 DateTime Tools Demo:")

        result = await client.call_tool("current_time", {"timezone_offset": 0})
        print(f"  current_time (UTC): {result}")

        result = await client.call_tool("days_between", {"date1": "2025-01-01", "date2": "2025-12-31"})
        print(f"  days_between(2025-01-01, 2025-12-31): {result}")

        result = await client.call_tool("is_leap_year", {"year": 2024})
        print(f"  is_leap_year(2024): {result}")

        # ── Demo: Read a resource ──────────────────────────────
        print("\n📄 Resource Demo:")
        resource_content = await client.read_resource("info://server/status")
        print(f"  Server status: {resource_content}")

        print("\n✅ All demos completed successfully!")


if __name__ == "__main__":
    asyncio.run(main())
