import os
import base64
from pygost.gost3412 import GOST3412Kuznechik
from pygost.gost34112012256 import GOST34112012256
from pygost.gost3410 import GOST3410Curve
from pygost.gost3410 import prv_unmarshal, pub_marshal, pub_unmarshal
from pygost.gost3410 import sign, verify
from pygost.utils import bytes2long, long2bytes


class GOSTCrypto:
    
    def __init__(self):
        self.curve = GOST3410Curve(
            p=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFD97,
            a=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFD94,
            b=0x00000000000000000000000000000000000000000000000000000000000000a6,
            q=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF6C611070995AD10045841B09B761B893,
            x=0x0000000000000000000000000000000000000000000000000000000000000001,
            y=0x8D91E471E0989CDA27DF505A453F2B7635294F2DDF23E3B122ACC99C9E9F1E14,
        )
    
    def generate_key_pair(self):
        private_key = bytes2long(os.urandom(32)) % self.curve.q
        public_key = self.curve.exp(private_key)
        private_key_bytes = long2bytes(private_key, 32)
        public_key_bytes = pub_marshal(public_key)
        return {
            'private': base64.b64encode(private_key_bytes).decode('utf-8'),
            'public': base64.b64encode(public_key_bytes).decode('utf-8')
        }
    
    def encrypt_kuznechik(self, data, key=None):
        if key is None:
            key = os.urandom(32)
        else:
            if isinstance(key, str):
                key = base64.b64decode(key)
        cipher = GOST3412Kuznechik(key)
        data_bytes = data.encode('utf-8')
        padding_length = 16 - (len(data_bytes) % 16)
        padded_data = data_bytes + bytes([padding_length] * padding_length)
        encrypted = b''
        for i in range(0, len(padded_data), 16):
            block = padded_data[i:i+16]
            encrypted += cipher.encrypt(block)
        encrypted_b64 = base64.b64encode(encrypted).decode('utf-8')
        key_b64 = base64.b64encode(key).decode('utf-8')
        return encrypted_b64, key_b64
    
    def decrypt_kuznechik(self, encrypted_data_b64, key_b64):
        try:
            encrypted = base64.b64decode(encrypted_data_b64)
            key = base64.b64decode(key_b64)
            cipher = GOST3412Kuznechik(key)
            decrypted = b''
            for i in range(0, len(encrypted), 16):
                block = encrypted[i:i+16]
                decrypted += cipher.decrypt(block)
            padding_length = decrypted[-1]
            decrypted = decrypted[:-padding_length]
            return decrypted.decode('utf-8')
        except Exception as e:
            raise Exception(f"Ошибка расшифрования: {e}")
    
    def sign_data(self, data, private_key_b64):
        try:
            private_key_bytes = base64.b64decode(private_key_b64)
            private_key = bytes2long(private_key_bytes)
            if isinstance(data, str):
                data_bytes = data.encode('utf-8')
            elif isinstance(data, bytes):
                data_bytes = data
            else:
                raise ValueError("Данные должны быть строкой или байтами")
            hasher = GOST34112012256()
            hasher.update(data_bytes)
            data_hash = hasher.digest()
            signature = sign(self.curve, private_key, data_hash)
            signature_bytes = signature
            return base64.b64encode(signature_bytes).decode('utf-8')
        except Exception as e:
            raise Exception(f"Ошибка создания подписи: {e}")
    
    def verify_signature(self, data, signature_b64, public_key_b64):
        try:
            signature = base64.b64decode(signature_b64)
            public_key_bytes = base64.b64decode(public_key_b64)
            public_key = pub_unmarshal(public_key_bytes)
            if isinstance(data, str):
                data_bytes = data.encode('utf-8')
            elif isinstance(data, bytes):
                data_bytes = data
            else:
                raise ValueError("Данные должны быть строкой или байтами")
            hasher = GOST34112012256()
            hasher.update(data_bytes)
            data_hash = hasher.digest()
            return verify(self.curve, public_key, data_hash, signature)
        except Exception as e:
            print(f"Ошибка проверки подписи: {e}")
            return False
    
    def hash_data(self, data):
        hasher = GOST34112012256()
        if isinstance(data, str):
            data = data.encode('utf-8')
        hasher.update(data)
        return hasher.hexdigest()
    
    def encrypt_file_kuznechik(self, file_path, output_path=None, key=None):
        if key is None:
            key = os.urandom(32)
        else:
            if isinstance(key, str):
                key = base64.b64decode(key)
        cipher = GOST3412Kuznechik(key)
        if output_path is None:
            output_path = file_path + '.encrypted'
        with open(file_path, 'rb') as f_in, open(output_path, 'wb') as f_out:
            while True:
                block = f_in.read(16)
                if not block:
                    break
                if len(block) < 16:
                    padding_length = 16 - len(block)
                    block += bytes([padding_length] * padding_length)
                encrypted_block = cipher.encrypt(block)
                f_out.write(encrypted_block)
        key_b64 = base64.b64encode(key).decode('utf-8')
        return output_path, key_b64
    
    def decrypt_file_kuznechik(self, encrypted_file_path, output_path, key_b64):
        try:
            key = base64.b64decode(key_b64)
            cipher = GOST3412Kuznechik(key)
            with open(encrypted_file_path, 'rb') as f_in, open(output_path, 'wb') as f_out:
                while True:
                    encrypted_block = f_in.read(16)
                    if not encrypted_block:
                        break
                    decrypted_block = cipher.decrypt(encrypted_block)
                    f_out.write(decrypted_block)
                f_out.seek(-1, 2)
                padding_length = f_out.read(1)[0]
                f_out.seek(-padding_length, 2)
                f_out.truncate()
            return output_path
        except Exception as e:
            raise Exception(f"Ошибка расшифрования файла: {e}")
    
    def encrypt_file_bytes(self, file_bytes, key=None):
        if key is None:
            key = os.urandom(32)
        else:
            if isinstance(key, str):
                key = base64.b64decode(key)
        cipher = GOST3412Kuznechik(key)
        padding_length = 16 - (len(file_bytes) % 16)
        padded_data = file_bytes + bytes([padding_length] * padding_length)
        encrypted = b''
        for i in range(0, len(padded_data), 16):
            block = padded_data[i:i+16]
            encrypted += cipher.encrypt(block)
        key_b64 = base64.b64encode(key).decode('utf-8')
        return encrypted, key_b64
    
    def decrypt_file_bytes(self, encrypted_bytes, key_b64):
        try:
            key = base64.b64decode(key_b64)
            cipher = GOST3412Kuznechik(key)
            decrypted = b''
            for i in range(0, len(encrypted_bytes), 16):
                block = encrypted_bytes[i:i+16]
                decrypted += cipher.decrypt(block)
            padding_length = decrypted[-1]
            decrypted = decrypted[:-padding_length]
            return decrypted
        except Exception as e:
            raise Exception(f"Ошибка расшифрования файла: {e}")

