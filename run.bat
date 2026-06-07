@echo off
REM RedBook-AI-Lab 启动脚本
REM 设置控制台编码为 UTF-8，解决中文乱码问题
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
echo 正在启动 RedBook-AI-Lab...
py -m streamlit run main.py
pause

