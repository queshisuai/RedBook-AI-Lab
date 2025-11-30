# RedBook-AI-Lab 启动脚本 (PowerShell)
Write-Host "正在激活虚拟环境..." -ForegroundColor Green

# 激活虚拟环境
& .\venv\Scripts\Activate.ps1

Write-Host "正在启动 RedBook-AI-Lab..." -ForegroundColor Green
streamlit run main.py

