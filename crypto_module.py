# -*- coding: utf-8 -*-
"""
Модуль криптографии с использованием ГОСТ Р 34.12-2015 и ГОСТ Р 34.10-2018
"""
import os
import base64
from pygost.gost3412 import GOST3412Kuznechik
from pygost.gost34112012256 import GOST34112012256
from pygost.gost3410 import GOST3410Curve
from pygost.gost3410 import prv_unmarshal, pub_marshal, pub_unmarshal
from pygost.gost3410 import sign, verify
from pygost.utils import bytes2long, long2bytes


class GOSTCrypto:
    """Класс для работы с криптографическими операциями по ГОСТ"""
    
    def __init__(self):
        """Инициализация криптографического модуля"""
        # Использование кривой для ГОСТ Р 34.10-2018
        self.curve = GOST3410Curve(
            p=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFD97,
            a=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFD94,
            b=0x00000000000000000000000000000000000000000000000000000000000000a6,
            q=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF6C611070995AD10045841B09B761B893,
            x=0x0000000000000000000000000000000000000000000000000000000000000001,
            y=0x8D91E471E0989CDA27DF505A453F2B7635294F2DDF23E3B122ACC99C9E9F1E14,
        )
    
    def generate_key_pair(self):
        """Генерация пары ключей для ЭЦП по ГОСТ Р 34.10-2018"""
        # Генерация приватного ключа (случайное число)
        private_key = bytes2long(os.urandom(32)) % self.curve.q
        
        # Генерация публичного ключа
        public_key = self.curve.exp(private_key)
        
        # Сериализация ключей
        private_key_bytes = long2bytes(private_key, 32)
        public_key_bytes = pub_marshal(public_key)
        
        return {
            'private': base64.b64encode(private_key_bytes).decode('utf-8'),
            'public': base64.b64encode(public_key_bytes).decode('utf-8')
        }
    
    def encrypt_kuznechik(self, data, key=None):
        """
        Шифрование данных алгоритмом Кузнечик (ГОСТ Р 34.12-2015)
        
        Args:
            data: Данные для шифрования (строка)
            key: Ключ шифрования (32 байта), если None - генерируется новый
        
        Returns:
            Кортеж (зашифрованные данные в base64, ключ в base64)
        """
        # Генерация или использование переданного ключа
        if key is None:
            key = os.urandom(32)
        else:
            if isinstance(key, str):
                key = base64.b64decode(key)
        
        # Инициализация шифра Кузнечик
        cipher = GOST3412Kuznechik(key)
        
        # Преобразование данных в байты
        data_bytes = data.encode('utf-8')
        
        # Дополнение данных до кратности 16 байтам (размер блока Кузнечика)
        padding_length = 16 - (len(data_bytes) % 16)
        padded_data = data_bytes + bytes([padding_length] * padding_length)
        
        # Шифрование блоками по 16 байт
        encrypted = b''
        for i in range(0, len(padded_data), 16):
            block = padded_data[i:i+16]
            encrypted += cipher.encrypt(block)
        
        # Кодирование в base64 для удобства передачи
        encrypted_b64 = base64.b64encode(encrypted).decode('utf-8')
        key_b64 = base64.b64encode(key).decode('utf-8')
        
        return encrypted_b64, key_b64
    
    def decrypt_kuznechik(self, encrypted_data_b64, key_b64):
        """
        Расшифрование данных алгоритмом Кузнечик (ГОСТ Р 34.12-2015)
        
        Args:
            encrypted_data_b64: Зашифрованные данные в base64
            key_b64: Ключ шифрования в base64
        
        Returns:
            Расшифрованная строка
        """
        try:
            # Декодирование из base64
            encrypted = base64.b64decode(encrypted_data_b64)
            key = base64.b64decode(key_b64)
            
            # Инициализация шифра
            cipher = GOST3412Kuznechik(key)
            
            # Расшифрование блоками по 16 байт
            decrypted = b''
            for i in range(0, len(encrypted), 16):
                block = encrypted[i:i+16]
                decrypted += cipher.decrypt(block)
            
            # Удаление дополнения
            padding_length = decrypted[-1]
            decrypted = decrypted[:-padding_length]
            
            return decrypted.decode('utf-8')
            
        except Exception as e:
            raise Exception(f"Ошибка расшифрования: {e}")
    
    def sign_data(self, data, private_key_b64):
        """
        Создание ЭЦП для данных по ГОСТ Р 34.10-2018
        
        Args:
            data: Данные для подписи (строка или байты)
            private_key_b64: Приватный ключ в base64
        
        Returns:
            Подпись в base64
        """
        try:
            # Декодирование приватного ключа
            private_key_bytes = base64.b64decode(private_key_b64)
            private_key = bytes2long(private_key_bytes)
            
            # Преобразование данных в байты, если это строка
            if isinstance(data, str):
                data_bytes = data.encode('utf-8')
            elif isinstance(data, bytes):
                data_bytes = data
            else:
                raise ValueError("Данные должны быть строкой или байтами")
            
            # Хеширование данных по ГОСТ Р 34.11-2012 (Стрибог-256)
            hasher = GOST34112012256()
            hasher.update(data_bytes)
            data_hash = hasher.digest()
            
            # Создание подписи
            signature = sign(self.curve, private_key, data_hash)
            
            # Сериализация подписи
            signature_bytes = signature
            
            return base64.b64encode(signature_bytes).decode('utf-8')
            
        except Exception as e:
            raise Exception(f"Ошибка создания подписи: {e}")
    
    def verify_signature(self, data, signature_b64, public_key_b64):
        """
        Проверка ЭЦП по ГОСТ Р 34.10-2018
        
        Args:
            data: Исходные данные (строка или байты)
            signature_b64: Подпись в base64
            public_key_b64: Публичный ключ в base64
        
        Returns:
            True если подпись верна, False иначе
        """
        try:
            # Декодирование подписи и публичного ключа
            signature = base64.b64decode(signature_b64)
            public_key_bytes = base64.b64decode(public_key_b64)
            public_key = pub_unmarshal(public_key_bytes)
            
            # Преобразование данных в байты, если это строка
            if isinstance(data, str):
                data_bytes = data.encode('utf-8')
            elif isinstance(data, bytes):
                data_bytes = data
            else:
                raise ValueError("Данные должны быть строкой или байтами")
            
            # Хеширование данных
            hasher = GOST34112012256()
            hasher.update(data_bytes)
            data_hash = hasher.digest()
            
            # Проверка подписи
            return verify(self.curve, public_key, data_hash, signature)
            
        except Exception as e:
            print(f"Ошибка проверки подписи: {e}")
            return False
    
    def hash_data(self, data):
        """
        Хеширование данных по ГОСТ Р 34.11-2012 (Стрибог-256)
        
        Args:
            data: Данные для хеширования
        
        Returns:
            Хеш в шестнадцатеричном формате
        """
        hasher = GOST34112012256()
        if isinstance(data, str):
            data = data.encode('utf-8')
        hasher.update(data)
        return hasher.hexdigest()
    
    def encrypt_file_kuznechik(self, file_path, output_path=None, key=None):
        """
        Шифрование файла алгоритмом Кузнечик (ГОСТ Р 34.12-2015)
        
        Args:
            file_path: Путь к файлу для шифрования
            output_path: Путь для сохранения зашифрованного файла (если None - создаётся автоматически)
            key: Ключ шифрования (32 байта), если None - генерируется новый
        
        Returns:
            Кортеж (путь к зашифрованному файлу, ключ в base64)
        """
        # Генерация или использование переданного ключа
        if key is None:
            key = os.urandom(32)
        else:
            if isinstance(key, str):
                key = base64.b64decode(key)
        
        # Инициализация шифра
        cipher = GOST3412Kuznechik(key)
        
        # Определение пути для зашифрованного файла
        if output_path is None:
            output_path = file_path + '.encrypted'
        
        # Чтение и шифрование файла блоками
        with open(file_path, 'rb') as f_in, open(output_path, 'wb') as f_out:
            while True:
                # Читаем блок данных (16 байт - размер блока Кузнечика)
                block = f_in.read(16)
                if not block:
                    break
                
                # Дополнение последнего блока до 16 байт
                if len(block) < 16:
                    padding_length = 16 - len(block)
                    block += bytes([padding_length] * padding_length)
                
                # Шифрование блока
                encrypted_block = cipher.encrypt(block)
                f_out.write(encrypted_block)
        
        key_b64 = base64.b64encode(key).decode('utf-8')
        return output_path, key_b64
    
    def decrypt_file_kuznechik(self, encrypted_file_path, output_path, key_b64):
        """
        Расшифрование файла алгоритмом Кузнечик (ГОСТ Р 34.12-2015)
        
        Args:
            encrypted_file_path: Путь к зашифрованному файлу
            output_path: Путь для сохранения расшифрованного файла
            key_b64: Ключ шифрования в base64
        
        Returns:
            Путь к расшифрованному файлу
        """
        try:
            # Декодирование ключа
            key = base64.b64decode(key_b64)
            
            # Инициализация шифра
            cipher = GOST3412Kuznechik(key)
            
            # Расшифрование файла блоками
            with open(encrypted_file_path, 'rb') as f_in, open(output_path, 'wb') as f_out:
                while True:
                    # Читаем зашифрованный блок (16 байт)
                    encrypted_block = f_in.read(16)
                    if not encrypted_block:
                        break
                    
                    # Расшифрование блока
                    decrypted_block = cipher.decrypt(encrypted_block)
                    
                    # Запись блока (кроме последнего, где нужно убрать padding)
                    f_out.write(decrypted_block)
                
                # Удаление padding из последнего блока
                # Определяем размер файла и удаляем padding
                f_out.seek(-1, 2)  # Переход к последнему байту
                padding_length = f_out.read(1)[0]
                f_out.seek(-padding_length, 2)  # Переход к началу padding
                f_out.truncate()  # Удаление padding
            
            return output_path
            
        except Exception as e:
            raise Exception(f"Ошибка расшифрования файла: {e}")
    
    def encrypt_file_bytes(self, file_bytes, key=None):
        """
        Шифрование файла из байтов (для работы через API)
        
        Args:
            file_bytes: Байты файла
            key: Ключ шифрования, если None - генерируется новый
        
        Returns:
            Кортеж (зашифрованные байты, ключ в base64)
        """
        # Генерация или использование переданного ключа
        if key is None:
            key = os.urandom(32)
        else:
            if isinstance(key, str):
                key = base64.b64decode(key)
        
        # Инициализация шифра
        cipher = GOST3412Kuznechik(key)
        
        # Дополнение данных до кратности 16 байтам
        padding_length = 16 - (len(file_bytes) % 16)
        padded_data = file_bytes + bytes([padding_length] * padding_length)
        
        # Шифрование блоками по 16 байт
        encrypted = b''
        for i in range(0, len(padded_data), 16):
            block = padded_data[i:i+16]
            encrypted += cipher.encrypt(block)
        
        key_b64 = base64.b64encode(key).decode('utf-8')
        return encrypted, key_b64
    
    def decrypt_file_bytes(self, encrypted_bytes, key_b64):
        """
        Расшифрование файла из байтов (для работы через API)
        
        Args:
            encrypted_bytes: Зашифрованные байты
            key_b64: Ключ шифрования в base64
        
        Returns:
            Расшифрованные байты
        """
        try:
            # Декодирование ключа
            key = base64.b64decode(key_b64)
            
            # Инициализация шифра
            cipher = GOST3412Kuznechik(key)
            
            # Расшифрование блоками по 16 байт
            decrypted = b''
            for i in range(0, len(encrypted_bytes), 16):
                block = encrypted_bytes[i:i+16]
                decrypted += cipher.decrypt(block)
            
            # Удаление дополнения
            padding_length = decrypted[-1]
            decrypted = decrypted[:-padding_length]
            
            return decrypted
            
        except Exception as e:
            raise Exception(f"Ошибка расшифрования файла: {e}")


