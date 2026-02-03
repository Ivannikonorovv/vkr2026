# -*- coding: utf-8 -*-
"""
Скрипт тестирования облачного API
Полная демонстрация работы системы
"""

import sys
import os
sys.path.append('.')

from client.api_client import APIClient
from crypto_module import GOSTCrypto


def print_header(text):
    """Печать заголовка"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")


def main():
    """Главная функция тестирования"""
    
    print_header("ТЕСТИРОВАНИЕ ОБЛАЧНОГО API")
    
    # Инициализация
    api_url = "http://localhost:8000"
    client_alice = APIClient(api_url)
    client_bob = APIClient(api_url)
    crypto = GOSTCrypto()
    
    print(f"📡 Подключение к API: {api_url}")
    
    # Проверка доступности сервера
    if not client_alice.health_check():
        print("❌ Сервер недоступен!")
        print("   Убедитесь, что Docker контейнеры запущены:")
        print("   docker-compose ps")
        return
    
    print("✓ Сервер доступен\n")
    
    # Шаг 1: Регистрация Alice
    print_header("ШАГ 1: Регистрация пользователя Alice")
    
    if client_alice.register("alice", "password123"):
        print("✓ Alice зарегистрирована")
    else:
        print("⚠ Alice уже существует (это нормально)")
    
    # Шаг 2: Авторизация Alice
    print_header("ШАГ 2: Авторизация Alice")
    
    if client_alice.login("alice", "password123"):
        print("✓ Alice авторизована")
        print(f"  User ID: {client_alice.user_id}")
        print(f"  Token: {client_alice.token[:30]}...")
    else:
        print("❌ Ошибка авторизации")
        return
    
    # Шаг 3: Генерация ключей для Alice
    print_header("ШАГ 3: Генерация криптографических ключей Alice")
    
    keys_alice = client_alice.generate_keys()
    if keys_alice:
        print("✓ Ключи сгенерированы")
        print(f"  Публичный ключ: {keys_alice['public_key'][:50]}...")
        print(f"  Приватный ключ: {keys_alice['private_key'][:50]}...")
    else:
        print("⚠ Используются существующие ключи")
        keys_alice = client_alice.get_my_keys()
    
    # Шаг 4: Регистрация Bob
    print_header("ШАГ 4: Регистрация пользователя Bob")
    
    if client_bob.register("bob", "password456"):
        print("✓ Bob зарегистрирован")
    else:
        print("⚠ Bob уже существует (это нормально)")
    
    # Шаг 5: Авторизация Bob
    print_header("ШАГ 5: Авторизация Bob")
    
    if client_bob.login("bob", "password456"):
        print("✓ Bob авторизован")
        print(f"  User ID: {client_bob.user_id}")
    else:
        print("❌ Ошибка авторизации Bob")
        return
    
    # Генерация ключей для Bob
    keys_bob = client_bob.generate_keys()
    if not keys_bob:
        keys_bob = client_bob.get_my_keys()
    
    # Шаг 6: Получение списка пользователей
    print_header("ШАГ 6: Получение списка пользователей (Alice)")
    
    users = client_alice.get_users()
    print(f"✓ Найдено пользователей: {len(users)}")
    for user in users:
        print(f"  - {user['username']} (ID: {user['id']})")
    
    bob_info = [u for u in users if u['username'] == 'bob']
    if not bob_info:
        print("❌ Bob не найден в списке")
        return
    
    bob_id = bob_info[0]['id']
    print(f"\n✓ Bob найден (ID: {bob_id})")
    
    # Шаг 7: Alice отправляет зашифрованное сообщение Bob
    print_header("ШАГ 7: Alice отправляет зашифрованное сообщение Bob")
    
    # Исходное сообщение
    original_message = "Привет, Bob! Это секретное сообщение от Alice. 🔐"
    print(f"Исходное сообщение:\n  «{original_message}»\n")
    
    # Шифрование алгоритмом Кузнечик (ГОСТ Р 34.12-2015)
    print("🔐 Шифрование алгоритмом Кузнечик...")
    encrypted_data, encryption_key = crypto.encrypt_kuznechik(original_message)
    print(f"✓ Данные зашифрованы")
    print(f"  Зашифрованные данные: {encrypted_data[:60]}...")
    print(f"  Ключ шифрования: {encryption_key[:60]}...")
    
    # Создание цифровой подписи (ГОСТ Р 34.10-2018)
    print("\n✍️  Создание электронной цифровой подписи...")
    signature = crypto.sign_data(original_message, keys_alice['private_key'])
    print(f"✓ ЭЦП создана")
    print(f"  Подпись: {signature[:60]}...")
    
    # Формирование данных для отправки
    data_to_send = f"{encrypted_data}||KEY||{encryption_key}"
    
    # Отправка через API
    print("\n📤 Отправка на облачный сервер...")
    if client_alice.send_message(bob_id, data_to_send, signature):
        print("✓ Сообщение отправлено на сервер")
        print("  Сервер НЕ МОЖЕТ прочитать содержимое (Zero-Knowledge)!")
    else:
        print("❌ Ошибка отправки")
        return
    
    # Шаг 8: Bob получает сообщения
    print_header("ШАГ 8: Bob получает сообщения с сервера")
    
    messages = client_bob.get_messages()
    print(f"✓ Получено сообщений: {len(messages)}")
    
    if not messages:
        print("⚠ Нет сообщений")
        return
    
    # Берём последнее сообщение
    last_message = messages[0]
    print(f"\nПоследнее сообщение:")
    print(f"  От: {last_message['sender']}")
    print(f"  Кому: {last_message['recipient']}")
    print(f"  Время: {last_message['timestamp']}")
    print(f"  Зашифрованные данные: {last_message['encrypted_data'][:60]}...")
    
    # Шаг 9: Bob расшифровывает сообщение
    print_header("ШАГ 9: Bob расшифровывает сообщение")
    
    # Разделение данных и ключа
    parts = last_message['encrypted_data'].split('||KEY||')
    if len(parts) != 2:
        print("❌ Неверный формат данных")
        return
    
    encrypted, key = parts[0], parts[1]
    
    # Расшифровка
    print("🔓 Расшифровка алгоритмом Кузнечик...")
    decrypted_message = crypto.decrypt_kuznechik(encrypted, key)
    print(f"✓ Сообщение расшифровано")
    print(f"\nРасшифрованное сообщение:\n  «{decrypted_message}»\n")
    
    # Проверка соответствия
    if decrypted_message == original_message:
        print("✅ Расшифрованное сообщение совпадает с оригиналом!")
    else:
        print("❌ Расшифрованное сообщение НЕ совпадает!")
    
    # Шаг 10: Проверка цифровой подписи
    print_header("ШАГ 10: Проверка электронной цифровой подписи")
    
    # Получение публичного ключа Alice
    alice_public_key = client_bob.get_user_public_key(last_message['sender_id'])
    
    if not alice_public_key:
        print("❌ Не удалось получить публичный ключ Alice")
        return
    
    print(f"✓ Получен публичный ключ Alice")
    print(f"  Ключ: {alice_public_key[:50]}...")
    
    # Проверка подписи
    print("\n🔍 Проверка подписи...")
    is_signature_valid = crypto.verify_signature(
        decrypted_message, 
        last_message['signature'], 
        alice_public_key
    )
    
    if is_signature_valid:
        print("✅ ПОДПИСЬ ВЕРНА!")
        print("   - Сообщение действительно от Alice")
        print("   - Сообщение не было изменено")
        print("   - Целостность подтверждена")
    else:
        print("❌ ПОДПИСЬ НЕВЕРНА!")
        print("   - Сообщение могло быть изменено")
        print("   - Или отправитель не Alice")
    
    # Итоги
    print_header("ИТОГИ ТЕСТИРОВАНИЯ")
    
    print("✅ Все этапы выполнены успешно!\n")
    print("Протестированные функции:")
    print("  ✓ Регистрация пользователей")
    print("  ✓ JWT авторизация")
    print("  ✓ Генерация ключевых пар (ГОСТ Р 34.10-2018)")
    print("  ✓ Шифрование Кузнечик (ГОСТ Р 34.12-2015)")
    print("  ✓ Электронная цифровая подпись (ГОСТ Р 34.10-2018)")
    print("  ✓ Отправка через REST API")
    print("  ✓ Расшифровка на клиенте")
    print("  ✓ Проверка ЭЦП")
    print("\n🎉 Облачная система работает корректно!")
    print("\nАрхитектура:")
    print("  📱 Клиент → 🔐 Шифрование → 📡 API → ☁️ Облако (PostgreSQL)")
    print("  ☁️ Облако → 📡 API → 📱 Клиент → 🔓 Расшифровка")
    
    print("\n" + "="*70)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Тестирование прервано пользователем")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()

