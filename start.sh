#!/bin/bash

echo "========================================"
echo "Система защищённого обмена данными"
echo "ГОСТ Р 34.12-2015 | ГОСТ Р 34.10-2018"
echo "========================================"
echo ""
echo "Запуск приложения..."
echo ""

# Проверка Python
if ! command -v python3 &> /dev/null; then
    echo "ОШИБКА: Python 3 не установлен!"
    echo "Установите Python 3 для продолжения."
    exit 1
fi

# Проверка зависимостей
python3 -c "import pygost" 2>/dev/null
if [ $? -ne 0 ]; then
    echo ""
    echo "Установка необходимых библиотек..."
    pip3 install -r requirements.txt
    echo ""
fi

# Запуск программы
echo "Запуск программы..."
echo ""
python3 main.py

if [ $? -ne 0 ]; then
    echo ""
    echo "Произошла ошибка при запуске!"
    echo "Проверьте файлы проекта."
    read -p "Нажмите Enter для выхода..."
fi


