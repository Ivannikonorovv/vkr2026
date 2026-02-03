# -*- coding: utf-8 -*-
"""
Скрипт тестирования системы
Проверяет работоспособность всех компонентов
"""

import sys
import os


def print_header(text):
    """Печать заголовка"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")


def test_imports():
    """Тест импорта модулей"""
    print_header("ТЕСТ 1: Проверка импорта модулей")
    
    modules = [
        ('pygost', 'Библиотека ГОСТ'),
        ('cryptography', 'Библиотека cryptography'),
        ('tkinter', 'GUI библиотека tkinter'),
        ('sqlite3', 'Библиотека SQLite')
    ]
    
    all_ok = True
    
    for module_name, description in modules:
        try:
            __import__(module_name)
            print(f"✓ {description:30} - OK")
        except ImportError as e:
            print(f"✗ {description:30} - ОШИБКА: {e}")
            all_ok = False
    
    return all_ok


def test_project_modules():
    """Тест импорта модулей проекта"""
    print_header("ТЕСТ 2: Проверка модулей проекта")
    
    modules = [
        ('database', 'Модуль базы данных'),
        ('crypto_module', 'Модуль криптографии'),
        ('gui_module', 'Модуль GUI')
    ]
    
    all_ok = True
    
    for module_name, description in modules:
        try:
            __import__(module_name)
            print(f"✓ {description:30} - OK")
        except Exception as e:
            print(f"✗ {description:30} - ОШИБКА: {e}")
            all_ok = False
    
    return all_ok


def test_database():
    """Тест базы данных"""
    print_header("ТЕСТ 3: Проверка работы с БД")
    
    try:
        from database import Database
        
        # Создание тестовой БД
        db = Database("test_db.db")
        print("✓ Инициализация БД - OK")
        
        # Тест регистрации
        success, user_id = db.register_user("test_user", "test_password")
        if success:
            print("✓ Регистрация пользователя - OK")
        else:
            print(f"✗ Регистрация пользователя - ОШИБКА: {user_id}")
            return False
        
        # Тест аутентификации
        success, result = db.authenticate_user("test_user", "test_password")
        if success:
            print("✓ Аутентификация пользователя - OK")
        else:
            print(f"✗ Аутентификация - ОШИБКА: {result}")
            return False
        
        # Удаление тестовой БД
        os.remove("test_db.db")
        print("✓ Удаление тестовой БД - OK")
        
        return True
        
    except Exception as e:
        print(f"✗ Критическая ошибка БД: {e}")
        if os.path.exists("test_db.db"):
            os.remove("test_db.db")
        return False


def test_crypto():
    """Тест криптографии"""
    print_header("ТЕСТ 4: Проверка криптографических функций")
    
    try:
        from crypto_module import GOSTCrypto
        
        crypto = GOSTCrypto()
        print("✓ Инициализация крипто-модуля - OK")
        
        # Тест шифрования
        test_message = "Тестовое сообщение для шифрования"
        encrypted, key = crypto.encrypt_kuznechik(test_message)
        print("✓ Шифрование Кузнечик - OK")
        
        # Тест расшифрования
        decrypted = crypto.decrypt_kuznechik(encrypted, key)
        if decrypted == test_message:
            print("✓ Расшифрование Кузнечик - OK")
        else:
            print("✗ Расшифрование - данные не совпадают")
            return False
        
        # Тест генерации ключей
        keys = crypto.generate_key_pair()
        if keys['public'] and keys['private']:
            print("✓ Генерация ключевой пары - OK")
        else:
            print("✗ Генерация ключей - ключи пустые")
            return False
        
        # Тест подписи
        signature = crypto.sign_data(test_message, keys['private'])
        print("✓ Создание ЭЦП - OK")
        
        # Тест проверки подписи
        is_valid = crypto.verify_signature(test_message, signature, keys['public'])
        if is_valid:
            print("✓ Проверка ЭЦП - OK")
        else:
            print("✗ Проверка ЭЦП - подпись не прошла проверку")
            return False
        
        # Тест хеширования
        hash_value = crypto.hash_data(test_message)
        if len(hash_value) == 64:  # 256 бит = 64 hex символа
            print("✓ Хеширование Стрибог-256 - OK")
        else:
            print(f"✗ Хеширование - неверная длина хеша: {len(hash_value)}")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Критическая ошибка криптографии: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_integration():
    """Интеграционный тест"""
    print_header("ТЕСТ 5: Интеграционный тест")
    
    try:
        from database import Database
        from crypto_module import GOSTCrypto
        
        # Создание тестовой системы
        db = Database("integration_test.db")
        crypto = GOSTCrypto()
        
        # Регистрация двух пользователей
        success1, user1_id = db.register_user("alice", "password123")
        success2, user2_id = db.register_user("bob", "password456")
        
        if not (success1 and success2):
            print("✗ Не удалось создать тестовых пользователей")
            return False
        
        print("✓ Созданы тестовые пользователи Alice и Bob")
        
        # Генерация ключей для Alice
        alice_keys = crypto.generate_key_pair()
        db.update_user_keys(user1_id, alice_keys['public'], alice_keys['private'])
        print("✓ Сгенерированы ключи для Alice")
        
        # Alice отправляет сообщение Bob
        message = "Привет, Bob! Это секретное сообщение от Alice."
        encrypted, enc_key = crypto.encrypt_kuznechik(message)
        signature = crypto.sign_data(message, alice_keys['private'])
        
        data_to_save = f"{encrypted}||KEY||{enc_key}"
        db.save_message(user1_id, user2_id, data_to_save, signature)
        print("✓ Alice отправила зашифрованное сообщение Bob")
        
        # Bob получает сообщения
        messages = db.get_user_messages(user2_id)
        if len(messages) > 0:
            print("✓ Bob получил сообщение")
            
            # Bob расшифровывает
            msg = messages[0]
            parts = msg['encrypted_data'].split('||KEY||')
            decrypted = crypto.decrypt_kuznechik(parts[0], parts[1])
            
            if decrypted == message:
                print("✓ Bob успешно расшифровал сообщение")
            else:
                print("✗ Расшифрованное сообщение не совпадает")
                return False
            
            # Bob проверяет подпись
            alice_info = db.get_user_info(user1_id)
            is_valid = crypto.verify_signature(decrypted, msg['signature'], 
                                              alice_info['public_key'])
            
            if is_valid:
                print("✓ Bob подтвердил подпись Alice")
            else:
                print("✗ Подпись Alice не прошла проверку")
                return False
        else:
            print("✗ Bob не получил сообщений")
            return False
        
        # Удаление тестовой БД
        os.remove("integration_test.db")
        print("✓ Интеграционный тест пройден успешно!")
        
        return True
        
    except Exception as e:
        print(f"✗ Ошибка интеграционного теста: {e}")
        import traceback
        traceback.print_exc()
        if os.path.exists("integration_test.db"):
            os.remove("integration_test.db")
        return False


def main():
    """Главная функция тестирования"""
    print("\n")
    print("*" * 60)
    print("*" + " " * 58 + "*")
    print("*  СИСТЕМА ТЕСТИРОВАНИЯ ЗАЩИЩЁННОГО ОБМЕНА ДАННЫМИ       *")
    print("*" + " " * 58 + "*")
    print("*" * 60)
    
    tests = [
        ("Импорт внешних библиотек", test_imports),
        ("Импорт модулей проекта", test_project_modules),
        ("Работа с базой данных", test_database),
        ("Криптографические функции", test_crypto),
        ("Интеграционное тестирование", test_integration)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n✗ КРИТИЧЕСКАЯ ОШИБКА в тесте '{test_name}': {e}")
            results.append((test_name, False))
    
    # Итоги
    print_header("РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ ПРОЙДЕН" if result else "✗ НЕ ПРОЙДЕН"
        print(f"{test_name:40} - {status}")
    
    print(f"\nИтого: {passed}/{total} тестов пройдено")
    
    if passed == total:
        print("\n🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
        print("Система готова к использованию.")
    else:
        print("\n⚠️ НЕКОТОРЫЕ ТЕСТЫ НЕ ПРОЙДЕНЫ!")
        print("Проверьте установку зависимостей и целостность файлов.")
    
    print("\n" + "="*60 + "\n")
    input("Нажмите Enter для выхода...")


if __name__ == "__main__":
    main()


