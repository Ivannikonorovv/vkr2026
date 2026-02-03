@echo off
chcp 65001 >nul
echo ========================================
echo Запуск Backend API сервера
echo ========================================
echo.

cd server

python --version >nul 2>&1
if errorlevel 1 (
    echo ОШИБКА: Python не установлен!
    pause
    exit
)

echo Установка зависимостей...
pip install -r requirements.txt >nul 2>&1

echo.
echo Запуск сервера на http://localhost:8000
echo Документация: http://localhost:8000/docs
echo.
echo Нажмите Ctrl+C для остановки
echo.

python api.py

pause


