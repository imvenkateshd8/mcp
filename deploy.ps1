<#
.SYNOPSIS
    Deploy the FastMCP server to Azure App Service.

.DESCRIPTION
    This script creates all required Azure resources and deploys the MCP server
    as a Docker container to Azure App Service.

.PARAMETER ResourceGroup
    Name of the Azure resource group (created if it doesn't exist).

.PARAMETER AppName
    Name for the Azure App Service (must be globally unique).

.PARAMETER Location
    Azure region (default: eastus).

.PARAMETER ApiKey
    API key for authenticating MCP clients.

.EXAMPLE
    .\deploy.ps1 -ResourceGroup "mcp-rg" -AppName "my-mcp-server" -ApiKey "my-secret-key-123"
#>

param(
    [Parameter(Mandatory = $true)]
    [string]$ResourceGroup,

    [Parameter(Mandatory = $true)]
    [string]$AppName,

    [string]$Location = "eastus",

    [Parameter(Mandatory = $true)]
    [string]$ApiKey,

    [string]$Sku = "B1"
)

$ErrorActionPreference = "Stop"

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  MCP Server - Azure App Service Deployment" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# ── 1. Check Azure CLI ─────────────────────────────────────────
Write-Host "[1/7] Checking Azure CLI..." -ForegroundColor Yellow
try {
    az --version | Select-Object -First 1
} catch {
    Write-Error "Azure CLI is not installed. Install from https://aka.ms/installazurecli"
    exit 1
}

# ── 2. Verify login ────────────────────────────────────────────
Write-Host "[2/7] Verifying Azure login..." -ForegroundColor Yellow
$account = az account show 2>$null | ConvertFrom-Json
if (-not $account) {
    Write-Host "Not logged in. Running 'az login'..." -ForegroundColor Yellow
    az login
    $account = az account show | ConvertFrom-Json
}
Write-Host "  Logged in as: $($account.user.name)" -ForegroundColor Green
Write-Host "  Subscription: $($account.name)" -ForegroundColor Green

# ── 3. Create Resource Group ───────────────────────────────────
Write-Host "[3/7] Creating resource group '$ResourceGroup'..." -ForegroundColor Yellow
az group create --name $ResourceGroup --location $Location --output none
Write-Host "  Resource group ready." -ForegroundColor Green

# ── 4. Create App Service Plan ─────────────────────────────────
$PlanName = "$AppName-plan"
Write-Host "[4/7] Creating App Service Plan '$PlanName' (SKU: $Sku, Linux)..." -ForegroundColor Yellow
az appservice plan create `
    --name $PlanName `
    --resource-group $ResourceGroup `
    --is-linux `
    --sku $Sku `
    --output none
Write-Host "  App Service Plan ready." -ForegroundColor Green

# ── 5. Create Web App ──────────────────────────────────────────
Write-Host "[5/7] Creating Web App '$AppName'..." -ForegroundColor Yellow
az webapp create `
    --name $AppName `
    --resource-group $ResourceGroup `
    --plan $PlanName `
    --runtime "PYTHON:3.12" `
    --output none
Write-Host "  Web App created." -ForegroundColor Green

# ── 6. Configure App Settings ──────────────────────────────────
Write-Host "[6/7] Configuring app settings..." -ForegroundColor Yellow
az webapp config appsettings set `
    --name $AppName `
    --resource-group $ResourceGroup `
    --settings `
        MCP_API_KEY="$ApiKey" `
        SCM_DO_BUILD_DURING_DEPLOYMENT="true" `
        PORT="8000" `
    --output none

# Set startup command
az webapp config set `
    --name $AppName `
    --resource-group $ResourceGroup `
    --startup-file "gunicorn server.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000 --timeout 120" `
    --output none

Write-Host "  App settings configured." -ForegroundColor Green

# ── 7. Deploy the code ─────────────────────────────────────────
Write-Host "[7/7] Deploying application code..." -ForegroundColor Yellow

# Create a zip of the project for deployment
$ZipPath = "$env:TEMP\mcp-deploy.zip"
if (Test-Path $ZipPath) { Remove-Item $ZipPath }

# Package the app (exclude unnecessary files)
$ProjectRoot = Split-Path -Parent $PSScriptRoot
if (-not $ProjectRoot) { $ProjectRoot = $PSScriptRoot }
if (-not $ProjectRoot) { $ProjectRoot = "." }

Compress-Archive -Path @(
    "$ProjectRoot\server",
    "$ProjectRoot\requirements.txt"
) -DestinationPath $ZipPath -Force

az webapp deploy `
    --name $AppName `
    --resource-group $ResourceGroup `
    --src-path $ZipPath `
    --type zip `
    --output none

Write-Host "  Deployment complete!" -ForegroundColor Green

# ── Summary ─────────────────────────────────────────────────────
$AppUrl = "https://$AppName.azurewebsites.net"
$McpUrl = "$AppUrl/mcp"

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Deployment Successful!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "  App URL:     $AppUrl" -ForegroundColor White
Write-Host "  MCP Endpoint: $McpUrl" -ForegroundColor White
Write-Host "  API Key:     $ApiKey" -ForegroundColor White
Write-Host ""
Write-Host "  Test with:" -ForegroundColor Yellow
Write-Host "    `$env:MCP_SERVER_URL='$McpUrl'" -ForegroundColor Gray
Write-Host "    `$env:MCP_API_KEY='$ApiKey'" -ForegroundColor Gray
Write-Host "    python -m client.client" -ForegroundColor Gray
Write-Host ""
Write-Host "  VS Code MCP config (settings.json):" -ForegroundColor Yellow
Write-Host @"
    {
      "mcp": {
        "servers": {
          "azure-mcp-demo": {
            "type": "http",
            "url": "$McpUrl",
            "headers": {
              "Authorization": "Bearer $ApiKey"
            }
          }
        }
      }
    }
"@ -ForegroundColor Gray
Write-Host ""
