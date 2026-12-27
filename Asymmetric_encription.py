import random


def mod_pow(base, exponent, modulus):
    result = 1
    base = base % modulus  

    while exponent > 0:
        if (exponent % 2) == 1:
            result = (result * base) % modulus
        
        
        exponent = exponent >> 1 
        base = (base * base) % modulus  

    return result

def gcd(a, b):
    while b != 0:
        a, b = b, a % b
    return a

def mod_inverse(e, phi):
    original_phi = phi
    x0, x1 = 0, 1

    if phi == 1:
        return 0

    while e > 1:
        quotient = e // phi
        e, phi = phi, e % phi
        x0, x1 = x1 - quotient * x0, x0

    if x1 < 0:
        x1 += original_phi

    return x1
def is_prime(n, k=20):
    if n <= 1:
        return False
    if n <= 3:
        return True
    if n % 2 == 0:
        return False

    d = n - 1
    r = 0
    while d % 2 == 0:
        d //= 2
        r += 1

    for _ in range(k):
        a = random.randint(2, n - 2)
        x = mod_pow(a, d, n)

        if x == 1 or x == n - 1:
            continue

        for _ in range(r - 1):
            x = mod_pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False

    return True

def generate_large_prime(bits):
    while True:
        prime_candidate = random.getrandbits(bits) | (1 << bits - 1) | 1
        if is_prime(prime_candidate):
            return prime_candidate

def generate_keys(bits = 512):
    while True:
        p = generate_large_prime(bits)
        q = generate_large_prime(bits)

        if p != q:
            generate_large_prime(bits // 2)
            n = p * q
            phi = (p - 1) * (q - 1)
            e = 65537
            if gcd(e, phi) == 1:
                d = mod_inverse(e, phi)
                return (e, n), (d, n)
            break

def encrypt(message, public_key):
    e, n = public_key
    data = message.encode('utf-8')
    chunk_size = (n.bit_length() - 1) // 8
    chunks = []
    for i in range(0, len(data), chunk_size):
        part = data[i:i + chunk_size]
        part_int = int.from_bytes(part, byteorder='big')
        chunks.append(mod_pow(part_int, e, n))
    return chunks

def decrypt(ciphertext, private_key):
    d, n = private_key
    parts = []
    for c in ciphertext:
        m = mod_pow(c, d, n)
        length = (m.bit_length() + 7) // 8 or 1
        parts.append(m.to_bytes(length, byteorder="big"))
    return b"".join(parts).decode("utf-8", errors="ignore")