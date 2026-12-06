import os
import sys
import hashlib

password = "demo_password_123"


def hash_password(value):
    return hashlib.md5(value.encode()).hexdigest()
