# 检查依赖安装脚本

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
chcp 65001 | Out-Null

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "检查依赖安装状态" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 激活虚拟环境
if (Test-Path "venv\Scripts\Activate.ps1") {
    Write-Host "激活虚拟环境..." -ForegroundColor Green
    & .\venv\Scripts\Activate.ps1
} else {
    Write-Host "警告: 虚拟环境不存在！" -ForegroundColor Yellow
    Write-Host "请先运行: .\install_deps.ps1" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "检查已安装的依赖包..." -ForegroundColor Yellow
Write-Host ""

# 检查关键依赖
$required_packages = @(
    "streamlit",
    "ollama",
    "pyyaml",
    "pandas",
    "sqlalchemy",
    "psycopg2-binary",
    "python-dotenv",
    "passlib",
    "bcrypt",
    "pydantic"
)

$missing_packages = @()

foreach ($package in $required_packages) {
    $result = pip show $package 2>&1
    if ($LASTEXITCODE -eq 0) {
        $version = ($result | Select-String -Pattern "Version:").ToString().Split(":")[1].Trim()
        Write-Host "✓ $package ($version)" -ForegroundColor Green
    } else {
        Write-Host "✗ $package (未安装)" -ForegroundColor Red
        $missing_packages += $package
    }
}

Write-Host ""

if ($missing_packages.Count -gt 0) {
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "缺少以下依赖包：" -ForegroundColor Red
    Write-Host ($missing_packages -join ", ") -ForegroundColor Yellow
    Write-Host "========================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "请运行以下命令安装：" -ForegroundColor Cyan
    Write-Host "pip install -r requirements.txt" -ForegroundColor White
    Write-Host ""
    Write-Host "或运行安装脚本：" -ForegroundColor Cyan
    Write-Host ".\install_deps.ps1" -ForegroundColor White
} else {
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "所有依赖包已安装！" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
}

Write-Host ""

