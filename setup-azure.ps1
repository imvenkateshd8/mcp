#!/usr/bin/env pwsh
<#
.SYNOPSIS
    One-time setup: Create Azure resources + GitHub secrets for CI/CD.

.DESCRIPTION
    Run this ONCE before your first GitHub Actions deployment.
    It creates the Azure App Service and configures GitHub repo secrets.

.EXAMPLE
    .\setup-azure.ps1 -ResourceGroup "mcp-rg" -AppName "my-mcp-server" -ApiKey "my-secret-key" -GitHubRepo "yourusername/MCP"
#>

param(
    [Parameter(Mandatory)] [string]$ResourceGroup,
    [Parameter(Mandatory)] [string]$AppName,
    [Parameter(Mandatory)] [string]$ApiKey,
    [Parameter(Mandatory)] [string]$GitHubRepo,   # e.g. "yourusername/MCP"
    [string]$Location = "eastus",
    [string]$Sku = "B1"
)

$ErrorActionPreference = "Stop"

Write-Host "`n=== Step 1: Azure Login ===" -ForegroundColor Cyan
$account = az account show 2>$null | ConvertFrom-Json
if (-not $account) { az login; $account = az account show | ConvertFrom-Json }
Write-Host "  Subscription: $($account.name) ($($account.id))"

Write-Host "`n=== Step 2: Create Resource Group ===" -ForegroundColor Cyan
az group create --name $ResourceGroup --location $Location --output none
Write-Host "  Created: $ResourceGroup"

Write-Host "`n=== Step 3: Create App Service Plan ===" -ForegroundColor Cyan
$PlanName = "$AppName-plan"
az appservice plan create --name $PlanName --resource-group $ResourceGroup --is-linux --sku $Sku --output none
Write-Host "  Created: $PlanName"

Write-Host "`n=== Step 4: Create Web App ===" -ForegroundColor Cyan
az webapp create --name $AppName --resource-group $ResourceGroup --plan $PlanName --runtime "PYTHON:3.12" --output none
Write-Host "  Created: $AppName"

Write-Host "`n=== Step 5: Create Service Principal for GitHub Actions ===" -ForegroundColor Cyan
$sp = az ad sp create-for-rbac `
    --name "github-deploy-$AppName" `
    --role contributor `
    --scopes "/subscriptions/$($account.id)/resourceGroups/$ResourceGroup" `
    --json-auth | ConvertFrom-Json

$spJson = $sp | ConvertTo-Json -Compress
Write-Host "  Service principal created."

Write-Host "`n=== Step 6: Set GitHub Secrets (requires 'gh' CLI) ===" -ForegroundColor Cyan
try {
    # Secrets
    $spJson | gh secret set AZURE_CREDENTIALS --repo $GitHubRepo
    $ApiKey  | gh secret set MCP_API_KEY --repo $GitHubRepo
    Write-Host "  Secrets set: AZURE_CREDENTIALS, MCP_API_KEY"

    # Variables
    gh variable set AZURE_WEBAPP_NAME --body $AppName --repo $GitHubRepo
    gh variable set AZURE_RESOURCE_GROUP --body $ResourceGroup --repo $GitHubRepo
    Write-Host "  Variables set: AZURE_WEBAPP_NAME, AZURE_RESOURCE_GROUP"
} catch {
    Write-Host "  'gh' CLI not found. Set these manually in GitHub:" -ForegroundColor Yellow
    Write-Host "  Repo > Settings > Secrets and variables > Actions" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "  SECRETS:" -ForegroundColor Yellow
    Write-Host "    AZURE_CREDENTIALS = $spJson" -ForegroundColor Gray
    Write-Host "    MCP_API_KEY       = $ApiKey" -ForegroundColor Gray
    Write-Host ""
    Write-Host "  VARIABLES:" -ForegroundColor Yellow
    Write-Host "    AZURE_WEBAPP_NAME    = $AppName" -ForegroundColor Gray
    Write-Host "    AZURE_RESOURCE_GROUP = $ResourceGroup" -ForegroundColor Gray
}

Write-Host "`n=== Done! ===" -ForegroundColor Green
Write-Host "  App URL:      https://$AppName.azurewebsites.net"
Write-Host "  MCP Endpoint: https://$AppName.azurewebsites.net/mcp"
Write-Host "  Next: Push code to GitHub and the workflow will deploy automatically.`n"
