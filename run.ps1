
# 设置控制台编码为 UTF-8，解决中文乱码问题
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
[Console]::InputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = "utf-8"
chcp 65001 | Out-Null

Write-Host  -ForegroundColor Green

# 激活虚拟环境
& .\venv\Scripts\Activate.ps1

Write-Host " RedBook-AI-Lab..." -ForegroundColor Green
# 使用环境变量启动 Streamlit，确保编码正确
$env:PYTHONIOENCODING = "utf-8"
streamlit run main.py

