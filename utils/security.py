# 本文件为利用 SHA-256 预哈希 + bcrypt 的密码加密与验证方案
import bcrypt
import hashlib

# 加密密码
def get_hash_password(password:str) -> str:
    if not password:
        raise ValueError('密码不能为空')

        # SHA-256 预哈希：固定 64 字符，规避 72 字节限制
    sha256_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(sha256_hash.encode('utf-8'), salt).decode('utf-8')


# 校验密码
def verify_password(plain_password: str, hashed_password: str) -> bool:
    if not plain_password or not hashed_password:
        return False
    sha256_hash = hashlib.sha256(plain_password.encode('utf-8')).hexdigest()
    return bcrypt.checkpw(
        sha256_hash.encode('utf-8'),
        hashed_password.encode('utf-8')
    )