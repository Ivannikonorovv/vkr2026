@echo off
chcp 65001 >nul
echo ========================================
echo Система защищённого обмена данными
echo ГОСТ Р 34.12-2015 ^| ГОСТ Р 34.10-2018
echo ========================================
echo.
echo Запуск приложения...
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo ОШИБКА: Python не установлен!
    echo Скачайте Python с https://www.python.org/downloads/
    echo.
    pause
    exit
)

echo Проверка зависимостей...
python -c "import pygost" >nul 2>&1
if errorlevel 1 (
    echo.
    echo Установка необходимых библиотек...
    pip install -r requirements.txt
    echo.
)

echo Запуск программы...
echo.
python main.py

if errorlevel 1 (
    echo.
    echo Произошла ошибка при запуске!
    echo Проверьте файлы проекта.
    pause
)


