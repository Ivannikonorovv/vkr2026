# -*- coding: utf-8 -*-
"""
Backend API для облачного развёртывания
FastAPI сервер для системы защищённого обмена данными
"""

from fastapi import FastAPI, HTTPException, Depends, status, UploadFile, File, Form
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
import jwt
import os
import base64
import uuid
from datetime import datetime, timedelta
import sys

# Добавляем родительскую директорию в путь для импорта модулей
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import Database
from crypto_module import GOSTCrypto

# Инициализация
app = FastAPI(
    title="Secure Exchange API",
    description="API для защищённого обмена данными с использованием ГОСТ алгоритмов",
    version="1.0.0"
)

# CORS для работы с веб-клиентами
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В production указать конкретные домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Секретный ключ для JWT (в production использовать переменные окружения)
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Инициализация модулей
db = Database(os.getenv("DATABASE_PATH", "secure_exchange.db"))
crypto = GOSTCrypto()
security = HTTPBearer()


# Модели данных
class UserRegister(BaseModel):
    username: str
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    username: str


class MessageSend(BaseModel):
    recipient_id: int
    encrypted_data: str
    signature: str


class MessageResponse(BaseModel):
    id: int
    sender: str
    recipient: str
    encrypted_data: str
    signature: str
    timestamp: str
    sender_id: int
    recipient_id: int
    message_type: str = "text"


class UserInfo(BaseModel):
    id: int
    username: str
    public_key: Optional[str] = None


class KeyPair(BaseModel):
    public_key: str
    private_key: str


class FileInfo(BaseModel):
    id: int
    message_id: Optional[int]
    sender: str
    recipient: str
    original_filename: str
    file_size: int
    file_type: Optional[str]
    timestamp: str
    sender_id: int
    recipient_id: int


# Настройка директории для хранения файлов
FILES_DIR = os.getenv("FILES_DIR", "encrypted_files")
os.makedirs(FILES_DIR, exist_ok=True)


# JWT функции
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Создание JWT токена"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Проверка JWT токена"""
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        return user_id
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )


# API Endpoints

@app.get("/")
async def root():
    """Корневой endpoint"""
    return {
        "message": "Secure Exchange API",
        "version": "1.0.0",
        "description": "API для защищённого обмена данными с ГОСТ алгоритмами"
    }


@app.post("/api/auth/register", status_code=status.HTTP_201_CREATED)
async def register(user: UserRegister):
    """Регистрация нового пользователя"""
    success, result = db.register_user(user.username, user.password)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result
        )
    
    # Генерация ключевой пары
    keys = crypto.generate_key_pair()
    db.update_user_keys(result, keys['public'], keys['private'])
    
    return {
        "message": "User registered successfully",
        "user_id": result,
        "username": user.username
    }


@app.post("/api/auth/login", response_model=Token)
async def login(user: UserLogin):
    """Авторизация пользователя"""
    success, result = db.authenticate_user(user.username, user.password)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=result
        )
    
    # Создание JWT токена
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": result}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": result,
        "username": user.username
    }


@app.get("/api/users/me", response_model=UserInfo)
async def get_current_user(user_id: int = Depends(verify_token)):
    """Получение информации о текущем пользователе"""
    user_info = db.get_user_info(user_id)
    
    if not user_info:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserInfo(
        id=user_info['id'],
        username=user_info['username'],
        public_key=user_info['public_key']
    )


@app.get("/api/users", response_model=List[UserInfo])
async def get_users(user_id: int = Depends(verify_token)):
    """Получение списка всех пользователей (кроме текущего)"""
    users = db.get_all_users(except_user_id=user_id)
    return [UserInfo(id=u['id'], username=u['username']) for u in users]


@app.get("/api/users/{user_id}/public-key")
async def get_user_public_key(user_id: int, current_user_id: int = Depends(verify_token)):
    """Получение публичного ключа пользователя"""
    user_info = db.get_user_info(user_id)
    
    if not user_info:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if not user_info['public_key']:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User has no public key"
        )
    
    return {"public_key": user_info['public_key']}


@app.post("/api/messages/send", status_code=status.HTTP_201_CREATED)
async def send_message(message: MessageSend, user_id: int = Depends(verify_token)):
    """Отправка зашифрованного сообщения"""
    message_id = db.save_message(
        user_id,
        message.recipient_id,
        message.encrypted_data,
        message.signature,
        message_type='text'
    )
    
    if not message_id:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save message"
        )
    
    return {"message": "Message sent successfully", "message_id": message_id}


@app.get("/api/messages", response_model=List[MessageResponse])
async def get_messages(user_id: int = Depends(verify_token)):
    """Получение всех сообщений пользователя"""
    messages = db.get_user_messages(user_id)
    
    return [
        MessageResponse(
            id=msg['id'],
            sender=msg['sender'],
            recipient=msg['recipient'],
            encrypted_data=msg['encrypted_data'],
            signature=msg['signature'],
            timestamp=msg['timestamp'],
            sender_id=msg['sender_id'],
            recipient_id=msg['recipient_id']
        )
        for msg in messages
    ]


@app.post("/api/crypto/generate-keys", response_model=KeyPair)
async def generate_keys(user_id: int = Depends(verify_token)):
    """Генерация новой пары ключей для пользователя"""
    keys = crypto.generate_key_pair()
    
    success = db.update_user_keys(user_id, keys['public'], keys['private'])
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update keys"
        )
    
    return KeyPair(
        public_key=keys['public'],
        private_key=keys['private']
    )


@app.get("/api/crypto/keys", response_model=KeyPair)
async def get_my_keys(user_id: int = Depends(verify_token)):
    """Получение своих ключей"""
    user_info = db.get_user_info(user_id)
    
    if not user_info:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return KeyPair(
        public_key=user_info['public_key'] or "",
        private_key=user_info['private_key'] or ""
    )


@app.get("/api/health")
async def health_check():
    """Health check endpoint для мониторинга"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }


# Запуск сервера
if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    
    print(f"Starting Secure Exchange API on {host}:{port}")
    print(f"Documentation available at http://{host}:{port}/docs")
    
    uvicorn.run(app, host=host, port=port)


