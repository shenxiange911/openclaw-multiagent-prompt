@echo off
chcp 65001 >nul
setlocal

echo ============================================
echo  OpenClaw MultiAgent Prompt Skill  Installer
echo ============================================

where python >nul 2>nul
if errorlevel 1 (
    echo [X] 未检测到 Python,请先安装 Python 3.8+
    pause
    exit /b 1
)

set TARGET=%USERPROFILE%\.openclaw\skills\multiagent_prompt
echo.
echo [+] 安装目录: %TARGET%
if not exist "%TARGET%" mkdir "%TARGET%"

xcopy /E /I /Y "%~dp0*" "%TARGET%\" >nul
if errorlevel 1 (
    echo [X] 复制失败
    pause
    exit /b 1
)

echo [√] 文件已复制
echo.
echo [+] 注册到 OpenClaw...
set REG=%USERPROFILE%\.openclaw\skills\registry.json
if not exist "%USERPROFILE%\.openclaw\skills" mkdir "%USERPROFILE%\.openclaw\skills"
if not exist "%REG%" echo {"skills":[]} > "%REG%"

python "%TARGET%\core\_register.py" "%TARGET%" "%REG%"

echo.
echo ============================================
echo  [√] 安装完成
echo  使用: python "%TARGET%\main.py"
echo ============================================
pause
