# -*- coding: utf-8 -*-
"""
Скрипт проверки установки и готовности системы
Быстрая диагностика всех компонентов
"""

import sys
import os


def check_python_version():
    """Проверка версии Python"""
    print("Проверка Python...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"  ✓ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"  ✗ Python {version.major}.{version.minor}.{version.micro} - Требуется 3.8+")
        return False


def check_modules():
    """Проверка установленных модулей"""
    print("\nПроверка библиотек...")
    
    required = {
        'pygost': 'Библиотека ГОСТ алгоритмов',
        'cryptography': 'Криптографические функции',
        'tkinter': 'Графический интерфейс',
        'sqlite3': 'База данных'
    }
    
    all_ok = True
    for module, description in required.items():
        try:
            __import__(module)
            print(f"  ✓ {description} - OK")
        except ImportError:
            print(f"  ✗ {description} - НЕ УСТАНОВЛЕНО")
            all_ok = False
    
    return all_ok


def check_project_files():
    """Проверка файлов проекта"""
    print("\nПроверка файлов проекта...")
    
    required_files = {
        'main.py': 'Главный файл',
        'gui_module.py': 'GUI модуль',
        'crypto_module.py': 'Крипто модуль',
        'database.py': 'Модуль БД',
        'requirements.txt': 'Зависимости'
    }
    
    all_ok = True
    for filename, description in required_files.items():
        if os.path.exists(filename):
            print(f"  ✓ {description} ({filename}) - OK")
        else:
            print(f"  ✗ {description} ({filename}) - НЕ НАЙДЕН")
            all_ok = False
    
    return all_ok


def check_documentation():
    """Проверка документации"""
    print("\nПроверка документации...")
    
    docs = [
        'README.md',
        'INSTALL.md',
        'USER_MANUAL.md',
        'GOST_INFO.md',
        'QUICKSTART.md'
    ]
    
    found = sum(1 for doc in docs if os.path.exists(doc))
    print(f"  ✓ Найдено {found}/{len(docs)} файлов документации")
    return found >= 3  # Хотя бы 3 файла должны быть


def check_can_import_modules():
    """Проверка возможности импорта модулей проекта"""
    print("\nПроверка импорта модулей проекта...")
    
    modules = ['database', 'crypto_module']
    
    all_ok = True
    for module in modules:
        try:
            __import__(module)
            print(f"  ✓ {module}.py - импортируется")
        except Exception as e:
            print(f"  ✗ {module}.py - ошибка: {e}")
            all_ok = False
    
    return all_ok


def main():
    """Главная функция"""
    print("\n" + "="*60)
    print("  ПРОВЕРКА УСТАНОВКИ И ГОТОВНОСТИ СИСТЕМЫ")
    print("="*60 + "\n")
    
    checks = [
        ("Версия Python", check_python_version),
        ("Библиотеки", check_modules),
        ("Файлы проекта", check_project_files),
        ("Документация", check_documentation),
        ("Импорт модулей", check_can_import_modules)
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"  ✗ Ошибка проверки: {e}")
            results.append((name, False))
    
    # Итоги
    print("\n" + "="*60)
    print("  РЕЗУЛЬТАТЫ ПРОВЕРКИ")
    print("="*60 + "\n")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ ОК" if result else "✗ ОШИБКА"
        print(f"  {name:20} - {status}")
    
    print(f"\n  Пройдено: {passed}/{total}")
    
    if passed == total:
        print("\n  🎉 ВСЁ ГОТОВО К РАБОТЕ!")
        print("  Запустите программу: python main.py")
    else:
        print("\n  ⚠️ ОБНАРУЖЕНЫ ПРОБЛЕМЫ!")
        print("  См. инструкцию: INSTALL.md")
        
        if not any(result for name, result in results if name == "Библиотеки"):
            print("\n  Установите зависимости:")
            print("  pip install -r requirements.txt")
    
    print("\n" + "="*60 + "\n")
    input("Нажмите Enter для выхода...")


if __name__ == "__main__":
    main()


