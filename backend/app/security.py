import hashlib,hmac,os
def _derive(plain:str,salt:bytes)->bytes:
    return hashlib.scrypt(plain.encode('utf-8'),salt=salt,n=2**14,r=8,p=1,dklen=32,maxmem=64 * 1024 * 1024)
def hash_password(plain:str)->str:
    salt=os.urandom(16)
    digest=_derive(plain,salt)
    return f"scrypt${salt.hex()}${digest.hex()}"

def verify_password(plain:str,stored:str)->bool:
    try:
        algorithm, salt_hex, hash_hex = stored.split("$")
        if algorithm != "scrypt":
            return False
        expected = bytes.fromhex(hash_hex)
        salt = bytes.fromhex(salt_hex)
    except ValueError:
        return False
    return hmac.compare_digest(_derive(plain, salt), expected)

DUMMY_HASH = hash_password(os.urandom(16).hex())