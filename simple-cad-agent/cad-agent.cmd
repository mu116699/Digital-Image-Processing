@echo off
chcp 65001 >nul
setlocal
set "REPO=G:\github\Digital-Image-Processing\simple-cad-agent"
set "PROBE=%TEMP%\cad-agent-probe.dwg"
title CAD Agent

if not exist "%REPO%\scripts\cad\cad_tool.py" (
  echo [ERROR] 找不到示例 agent 目录：%REPO%
  echo 请确认路径，或修改本脚本里的 REPO 变量。
  pause
  exit /b 1
)
cd /d "%REPO%"

echo ============================================
echo  CAD Agent  -  AutoCAD 无头自动化
echo  目录: %REPO%
echo ============================================
echo.
echo [1/3] 自检（不需要 AutoCAD 的部分）...
python scripts\cad\selfcheck.py --offline
echo.

echo [2/3] 端到端探测：临时建图 -^> 画矩形 -^> 读回 ...
python scripts\cad\cad_tool.py init   --dwg "%PROBE%" --force
python scripts\cad\cad_tool.py insert --dwg "%PROBE%" --shape rect --x 0 --y 0 --w 300 --h 200
python scripts\cad\cad_tool.py list   --dwg "%PROBE%"
if exist "%PROBE%" del /q "%PROBE%" >nul 2>&1
if exist "%PROBE:~0,-4%.bak" del /q "%PROBE:~0,-4%.bak" >nul 2>&1
echo.

echo [3/3] 图纸工作目录：D:\cad-work （可在 README 里看到白名单说明）
echo.
echo 日常用法（在本目录或任意位置执行，路径按实际调整）：
echo   python scripts\cad\cad_tool.py init   --dwg D:/cad-work/plan.dwg
echo   python scripts\cad\cad_tool.py insert --dwg D:/cad-work/plan.dwg --shape rect --x 0 --y 0 --w 300 --h 200
echo   python scripts\cad\cad_tool.py insert --dwg D:/cad-work/plan.dwg --shape circle --cx 100 --cy 100 --r 100
echo   python scripts\cad\cad_tool.py list   --dwg D:/cad-work/plan.dwg
echo.
echo 完整说明见本目录 README.md
echo.
pause
