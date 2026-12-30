import json
import base64
import os
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

class MockHSM:
    _private_key = None
    _public_key = None

    @classmethod
    def _ensure_keys(cls):
        if cls._private_key is None:
            cls._private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
            cls._public_key = cls._private_key.public_key()

    @classmethod
    def wrap_key(cls, dek: bytes) -> bytes:
        cls._ensure_keys()
        return cls._public_key.encrypt(
            dek,
            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
        )

    @classmethod
    def unwrap_key(cls, wrapped_dek: bytes) -> bytes:
        cls._ensure_keys()
        return cls._private_key.decrypt(
            wrapped_dek,
            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
        )

def encrypt_payment_data(payload_dict):
    payload_bytes = json.dumps(payload_dict).encode('utf-8')
    dek = AESGCM.generate_key(bit_length=256)
    iv = os.urandom(12)
    aesgcm = AESGCM(dek)
    ciphertext = aesgcm.encrypt(iv, payload_bytes, None)
    wrapped_dek = MockHSM.wrap_key(dek)
    wrapped_dek_len = len(wrapped_dek).to_bytes(2, byteorder='big')
    final_payload = wrapped_dek_len + wrapped_dek + iv + ciphertext
    return base64.b64encode(final_payload).decode('utf-8')

def decrypt_payment_data(encrypted_token):
    try:
        raw_data = base64.b64decode(encrypted_token.encode('utf-8'))
        wrapped_dek_len = int.from_bytes(raw_data[0:2], byteorder='big')
        wrapped_dek = raw_data[2: 2 + wrapped_dek_len]
        iv = raw_data[2 + wrapped_dek_len: 2 + wrapped_dek_len + 12]
        ciphertext = raw_data[2 + wrapped_dek_len + 12:]
        dek = MockHSM.unwrap_key(wrapped_dek)
        aesgcm = AESGCM(dek)
        plaintext = aesgcm.decrypt(iv, ciphertext, None)
        return json.loads(plaintext.decode('utf-8'))
    except Exception as e:
        print(f"Decryption error: {e}")
        return None
