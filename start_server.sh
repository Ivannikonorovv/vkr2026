#!/bin/bash

echo "========================================"
echo "Запуск Backend API сервера"
echo "========================================"
echo ""

cd server

if ! command -v python3 &> /dev/null; then
    echo "ОШИБКА: Python 3 не установлен!"
    exit 1
fi

echo "Установка зависимостей..."
pip3 install -r requirements.txt > /dev/null 2>&1

echo ""
echo "Запуск сервера на http://localhost:8000"
echo "Документация: http://localhost:8000/docs"
echo ""
echo "Нажмите Ctrl+C для остановки"
echo ""

python3 api.py


