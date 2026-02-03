# -*- coding: utf-8 -*-
"""
Демонстрационный скрипт для тестирования криптографических функций
Показывает работу алгоритмов ГОСТ без GUI
"""

from crypto_module import GOSTCrypto


def print_separator():
    print("\n" + "="*70 + "\n")


def demo_encryption():
    """Демонстрация шифрования алгоритмом Кузнечик"""
    print("ДЕМОНСТРАЦИЯ ШИФРОВАНИЯ (ГОСТ Р 34.12-2015 'Кузнечик')")
    print_separator()
    
    crypto = GOSTCrypto()
    
    # Исходное сообщение
    original_message = "Привет! Это секретное сообщение для ВКР по кибербезопасности."
    print(f"Исходное сообщение:\n{original_message}")
    print_separator()
    
    # Шифрование
    encrypted_data, key = crypto.encrypt_kuznechik(original_message)
    print(f"Зашифрованные данные (base64):\n{encrypted_data[:80]}...")
    print(f"\nКлюч шифрования (base64):\n{key[:80]}...")
    print_separator()
    
    # Расшифрование
    decrypted_message = crypto.decrypt_kuznechik(encrypted_data, key)
    print(f"Расшифрованное сообщение:\n{decrypted_message}")
    print_separator()
    
    # Проверка
    if original_message == decrypted_message:
        print("✓ УСПЕХ: Расшифрованное сообщение совпадает с оригиналом!")
    else:
        print("✗ ОШИБКА: Сообщения не совпадают!")


def demo_signature():
    """Демонстрация электронной цифровой подписи"""
    print("ДЕМОНСТРАЦИЯ ЭЦП (ГОСТ Р 34.10-2018)")
    print_separator()
    
    crypto = GOSTCrypto()
    
    # Генерация ключевой пары
    print("Генерация ключевой пары...")
    keys = crypto.generate_key_pair()
    print(f"Публичный ключ:\n{keys['public'][:80]}...")
    print(f"\nПриватный ключ:\n{keys['private'][:80]}...")
    print_separator()
    
    # Документ для подписи
    document = "Важный документ для подписи. Дата: 16.12.2025"
    print(f"Документ:\n{document}")
    print_separator()
    
    # Создание подписи
    print("Создание электронной цифровой подписи...")
    signature = crypto.sign_data(document, keys['private'])
    print(f"Подпись (base64):\n{signature[:80]}...")
    print_separator()
    
    # Проверка подписи с правильным ключом
    print("Проверка подписи с использованием публичного ключа...")
    is_valid = crypto.verify_signature(document, signature, keys['public'])
    
    if is_valid:
        print("✓ УСПЕХ: Подпись действительна!")
    else:
        print("✗ ОШИБКА: Подпись недействительна!")
    print_separator()
    
    # Попытка проверки с изменённым документом
    print("Попытка проверки подписи для изменённого документа...")
    modified_document = document + " (изменено)"
    is_valid_modified = crypto.verify_signature(modified_document, signature, keys['public'])
    
    if not is_valid_modified:
        print("✓ УСПЕХ: Подпись не прошла проверку для изменённого документа!")
        print("  (Это означает, что система защиты работает корректно)")
    else:
        print("✗ ОШИБКА: Подпись прошла проверку для изменённого документа!")


def demo_hash():
    """Демонстрация хеширования"""
    print("ДЕМОНСТРАЦИЯ ХЕШИРОВАНИЯ (ГОСТ Р 34.11-2012 'Стрибог-256')")
    print_separator()
    
    crypto = GOSTCrypto()
    
    data1 = "Текст для хеширования"
    data2 = "Текст для хеширования"
    data3 = "Текст для хеширования!"  # Изменён один символ
    
    hash1 = crypto.hash_data(data1)
    hash2 = crypto.hash_data(data2)
    hash3 = crypto.hash_data(data3)
    
    print(f"Данные 1: {data1}")
    print(f"Хеш 1:    {hash1}\n")
    
    print(f"Данные 2: {data2}")
    print(f"Хеш 2:    {hash2}\n")
    
    print(f"Данные 3: {data3}")
    print(f"Хеш 3:    {hash3}\n")
    
    print_separator()
    
    if hash1 == hash2:
        print("✓ Хеши идентичных данных совпадают")
    
    if hash1 != hash3:
        print("✓ Изменение одного символа полностью меняет хеш")


def main():
    """Главная функция"""
    print("\n")
    print("*" * 70)
    print("*" + " " * 68 + "*")
    print("*  ДЕМОНСТРАЦИЯ КРИПТОГРАФИЧЕСКИХ АЛГОРИТМОВ ГОСТ ДЛЯ ВКР         *")
    print("*" + " " * 68 + "*")
    print("*" * 70)
    print("\n")
    
    try:
        # Демонстрация шифрования
        demo_encryption()
        
        input("\nНажмите Enter для продолжения...")
        
        # Демонстрация ЭЦП
        demo_signature()
        
        input("\nНажмите Enter для продолжения...")
        
        # Демонстрация хеширования
        demo_hash()
        
        print("\n" + "="*70)
        print("ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n✗ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
    
    input("\nНажмите Enter для выхода...")


if __name__ == "__main__":
    main()


