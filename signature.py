from hash import sha256
from Asymmetric_encription import mod_pow, generate_keys

def sign(message, private_key):
    hashed_message = sha256(message)
    signature = mod_pow(int(hashed_message, 16) % private_key[1], private_key[0], private_key[1])
    return signature

def verify(message, signature, public_key):
    hashed_message = sha256(message)
    decrypted_signature = mod_pow(signature, public_key[0], public_key[1])
    return decrypted_signature == int(hashed_message, 16) % public_key[1]