# -*- coding: utf-8 -*-
"""
Клиент для работы с Backend API
Модуль для взаимодействия с облачным сервером
"""

import requests
from typing import Dict, List, Optional
import json


class APIClient:
    """Клиент для работы с Secure Exchange API"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Инициализация клиента
        
        Args:
            base_url: Базовый URL API сервера
        """
        self.base_url = base_url.rstrip('/')
        self.token = None
        self.user_id = None
        self.username = None
    
    def _get_headers(self) -> Dict[str, str]:
        """Получение headers с токеном авторизации"""
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers
    
    def register(self, username: str, password: str) -> bool:
        """
        Регистрация нового пользователя
        
        Args:
            username: Имя пользователя
            password: Пароль
        
        Returns:
            True если успешно, False иначе
        """
        try:
            response = requests.post(
                f"{self.base_url}/api/auth/register",
                json={"username": username, "password": password}
            )
            
            if response.status_code == 201:
                return True
            else:
                return False
                
        except Exception as e:
            print(f"Ошибка регистрации: {e}")
            return False
    
    def login(self, username: str, password: str) -> bool:
        """
        Авторизация пользователя
        
        Args:
            username: Имя пользователя
            password: Пароль
        
        Returns:
            True если успешно, False иначе
        """
        try:
            response = requests.post(
                f"{self.base_url}/api/auth/login",
                json={"username": username, "password": password}
            )
            
            if response.status_code == 200:
                data = response.json()
                self.token = data['access_token']
                self.user_id = data['user_id']
                self.username = data['username']
                return True
            else:
                return False
                
        except Exception as e:
            print(f"Ошибка авторизации: {e}")
            return False
    
    def get_current_user(self) -> Optional[Dict]:
        """Получение информации о текущем пользователе"""
        try:
            response = requests.get(
                f"{self.base_url}/api/users/me",
                headers=self._get_headers()
            )
            
            if response.status_code == 200:
                return response.json()
            return None
            
        except Exception as e:
            print(f"Ошибка получения пользователя: {e}")
            return None
    
    def get_users(self) -> List[Dict]:
        """Получение списка пользователей"""
        try:
            response = requests.get(
                f"{self.base_url}/api/users",
                headers=self._get_headers()
            )
            
            if response.status_code == 200:
                return response.json()
            return []
            
        except Exception as e:
            print(f"Ошибка получения пользователей: {e}")
            return []
    
    def get_user_public_key(self, user_id: int) -> Optional[str]:
        """Получение публичного ключа пользователя"""
        try:
            response = requests.get(
                f"{self.base_url}/api/users/{user_id}/public-key",
                headers=self._get_headers()
            )
            
            if response.status_code == 200:
                return response.json()['public_key']
            return None
            
        except Exception as e:
            print(f"Ошибка получения публичного ключа: {e}")
            return None
    
    def send_message(self, recipient_id: int, encrypted_data: str, signature: str) -> bool:
        """
        Отправка зашифрованного сообщения
        
        Args:
            recipient_id: ID получателя
            encrypted_data: Зашифрованные данные
            signature: Цифровая подпись
        
        Returns:
            True если успешно, False иначе
        """
        try:
            response = requests.post(
                f"{self.base_url}/api/messages/send",
                headers=self._get_headers(),
                json={
                    "recipient_id": recipient_id,
                    "encrypted_data": encrypted_data,
                    "signature": signature
                }
            )
            
            return response.status_code == 201
            
        except Exception as e:
            print(f"Ошибка отправки сообщения: {e}")
            return False
    
    def get_messages(self) -> List[Dict]:
        """Получение всех сообщений пользователя"""
        try:
            response = requests.get(
                f"{self.base_url}/api/messages",
                headers=self._get_headers()
            )
            
            if response.status_code == 200:
                return response.json()
            return []
            
        except Exception as e:
            print(f"Ошибка получения сообщений: {e}")
            return []
    
    def generate_keys(self) -> Optional[Dict]:
        """Генерация новой пары ключей"""
        try:
            response = requests.post(
                f"{self.base_url}/api/crypto/generate-keys",
                headers=self._get_headers()
            )
            
            if response.status_code == 200:
                return response.json()
            return None
            
        except Exception as e:
            print(f"Ошибка генерации ключей: {e}")
            return None
    
    def get_my_keys(self) -> Optional[Dict]:
        """Получение своих ключей"""
        try:
            response = requests.get(
                f"{self.base_url}/api/crypto/keys",
                headers=self._get_headers()
            )
            
            if response.status_code == 200:
                return response.json()
            return None
            
        except Exception as e:
            print(f"Ошибка получения ключей: {e}")
            return None
    
    def health_check(self) -> bool:
        """Проверка доступности сервера"""
        try:
            response = requests.get(
                f"{self.base_url}/api/health",
                timeout=5
            )
            return response.status_code == 200
        except:
            return False
    
    def logout(self):
        """Выход из системы"""
        self.token = None
        self.user_id = None
        self.username = None


