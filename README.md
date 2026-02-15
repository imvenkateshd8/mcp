# FastMCP Server on Azure App Service

A Model Context Protocol (MCP) server built with **FastMCP**, deployed to **Azure App Service**, with **API key authentication**.

## Project Structure

```
MCP/
├── server/
│   ├── main.py              # FastMCP server entry point
│   ├── auth.py              # API key authentication middleware
│   └── tools/
│       ├── calculator.py    # Math operations (add, subtract, multiply, etc.)
│       ├── text_tools.py    # Text processing (word count, hash, extract emails/URLs)
│       └── datetime_tools.py# Date/time utilities
├── client/
│   └── client.py            # Python MCP client example
├── .vscode/
│   └── mcp.json             # VS Code MCP client configuration
├── requirements.txt
├── Dockerfile
├── deploy.ps1               # Azure deployment script
├── .env.example
└── README.md
```

## Available Tools

| Category   | Tool                | Description                           |
|------------|---------------------|---------------------------------------|
| Calculator | `add`               | Add two numbers                       |
| Calculator | `subtract`          | Subtract b from a                     |
| Calculator | `multiply`          | Multiply two numbers                  |
| Calculator | `divide`            | Divide a by b                         |
| Calculator | `power`             | Raise base to exponent                |
| Calculator | `sqrt`              | Square root                           |
| Text       | `word_count`        | Count words, chars, sentences         |
| Text       | `reverse_text`      | Reverse text                          |
| Text       | `to_uppercase`      | Convert to uppercase                  |
| Text       | `to_lowercase`      | Convert to lowercase                  |
| Text       | `hash_text`         | Hash text (md5/sha1/sha256/sha512)    |
| Text       | `extract_emails`    | Extract email addresses               |
| Text       | `extract_urls`      | Extract URLs                          |
| DateTime   | `current_time`      | Get current date/time with timezone   |
| DateTime   | `days_between`      | Days between two dates                |
| DateTime   | `add_days`          | Add/subtract days from a date         |
| DateTime   | `is_leap_year`      | Check leap year                       |
| DateTime   | `timestamp_to_datetime` | Unix timestamp to datetime        |
| DateTime   | `datetime_to_timestamp` | Datetime to Unix timestamp        |

---

## 1. Local Development

### Setup

```powershell
# Create virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Create .env file
Copy-Item .env.example .env
# Edit .env and set your MCP_API_KEY
```

### Run the Server

```powershell
python -m server.main
```

The server starts at `http://localhost:8000` with the MCP endpoint at `http://localhost:8000/mcp`.

### Test with the Client

```powershell
# Set env vars (or update .env)
$env:MCP_SERVER_URL = "http://localhost:8000/mcp"
$env:MCP_API_KEY = "your-secret-api-key-here"

python -m client.client
```

---

## 2. Deploy to Azure App Service

### Prerequisites
- [Azure CLI](https://aka.ms/installazurecli) installed and logged in (`az login`)
- An Azure subscription

### One-Command Deployment

```powershell
.\deploy.ps1 -ResourceGroup "mcp-rg" -AppName "my-mcp-server" -ApiKey "my-secret-key-123"
```

This script will:
1. Create a resource group
2. Create an App Service Plan (Linux, B1 SKU)
3. Create a Web App with Python 3.12 runtime
4. Configure environment variables (`MCP_API_KEY`, `PORT`)
5. Set the startup command (gunicorn + uvicorn workers)
6. Deploy the code via zip deployment

### Manual Deployment (Alternative)

```powershell
# Login
az login

# Create resource group
az group create --name mcp-rg --location eastus

# Create App Service plan
az appservice plan create --name mcp-plan --resource-group mcp-rg --is-linux --sku B1

# Create web app
az webapp create --name my-mcp-server --resource-group mcp-rg --plan mcp-plan --runtime "PYTHON:3.12"

# Configure settings
az webapp config appsettings set --name my-mcp-server --resource-group mcp-rg --settings MCP_API_KEY="your-key" PORT="8000" SCM_DO_BUILD_DURING_DEPLOYMENT="true"

# Set startup command
az webapp config set --name my-mcp-server --resource-group mcp-rg --startup-file "gunicorn server.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000 --timeout 120"

# Deploy code
az webapp up --name my-mcp-server --resource-group mcp-rg --runtime "PYTHON:3.12"
```

---

## 3. Connect Clients

### VS Code (GitHub Copilot / MCP Client)

Add to your VS Code `settings.json` or use the `.vscode/mcp.json` file:

```json
{
  "mcp": {
    "servers": {
      "azure-mcp-demo": {
        "type": "http",
        "url": "https://my-mcp-server.azurewebsites.net/mcp",
        "headers": {
          "Authorization": "Bearer your-secret-key-123"
        }
      }
    }
  }
}
```

### Python Client

```python
import asyncio
from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport

async def main():
    transport = StreamableHttpTransport(
        url="https://my-mcp-server.azurewebsites.net/mcp",
        headers={"Authorization": "Bearer your-secret-key-123"},
    )
    async with Client(transport=transport) as client:
        tools = await client.list_tools()
        print(tools)
        result = await client.call_tool("add", {"a": 1, "b": 2})
        print(result)

asyncio.run(main())
```

### Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "azure-mcp-demo": {
      "type": "streamable-http",
      "url": "https://my-mcp-server.azurewebsites.net/mcp",
      "headers": {
        "Authorization": "Bearer your-secret-key-123"
      }
    }
  }
}
```

### cURL (Testing)

```bash
# List tools via MCP protocol
curl -X POST https://my-mcp-server.azurewebsites.net/mcp \
  -H "Authorization: Bearer your-secret-key-123" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"tools/list","id":1}'
```

---

## 4. Authentication

The server uses API key authentication via the `Authorization: Bearer <key>` header.

- Set `MCP_API_KEY` environment variable on the server
- Pass the key in the `Authorization` header from clients
- If `MCP_API_KEY` is empty/unset, auth is disabled (dev mode)
- The `/health` and `/` endpoints are always accessible without auth

---

## 5. Docker (Optional)

```powershell
# Build
docker build -t mcp-server .

# Run
docker run -p 8000:8000 -e MCP_API_KEY="your-key" mcp-server
```

## Cleanup

```powershell
# Delete all Azure resources
az group delete --name mcp-rg --yes --no-wait
```
