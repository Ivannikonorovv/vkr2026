# -*- coding: utf-8 -*-
"""
Главный файл приложения
Система защищённого обмена данными с использованием ГОСТ алгоритмов

Выпускная квалификационная работа
Направление: Кибербезопасность
Тема: Разработка программного средства защищённого обмена данными 
      в облачной инфраструктуре с применением алгоритмов 
      ГОСТ Р 34.12-2015 и ГОСТ Р 34.10-2018
"""

import sys
import os

# Добавление кодировки UTF-8 для корректной работы с кириллицей
if sys.platform.startswith('win'):
    import locale
    locale.setlocale(locale.LC_ALL, 'ru_RU.UTF-8')

from gui_module import SecureExchangeGUI


def main():
    """Главная функция запуска приложения"""
    try:
        print("=" * 60)
        print("Запуск системы защищённого обмена данными")
        print("ГОСТ Р 34.12-2015 (Кузнечик) | ГОСТ Р 34.10-2018 (ЭЦП)")
        print("=" * 60)
        print()
        
        # Создание и запуск GUI приложения
        app = SecureExchangeGUI()
        app.run()
        
    except Exception as e:
        print(f"Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()
        input("Нажмите Enter для выхода...")


if __name__ == "__main__":
    main()


