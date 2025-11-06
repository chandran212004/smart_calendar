#!/usr/bin/env python3

import sys
import os
sys.path.append('/app')

from auth import get_password_hash, verify_password
from database import get_db, engine
from models import User
from sqlalchemy.orm import Session

def test_password_hashing():
    print("=== Password Hashing Debug ===")
    
    # Test password hashing
    test_password = "chandran123"
    hashed = get_password_hash(test_password)
    print(f"Original password: {test_password}")
    print(f"Generated hash: {hashed}")
    
    # Test verification with the same hash
    verify_result = verify_password(test_password, hashed)
    print(f"Verification result (should be True): {verify_result}")
    
    # Test with database user
    db = next(get_db())
    user = db.query(User).filter(User.username == "Chandran").first()
    if user:
        print(f"\nDatabase user found: {user.username}")
        print(f"Stored hash: {user.hashed_password}")
        
        # Test various common passwords
        test_passwords = ["chandran123", "chandran", "Chandran", "password", "123456"]
        for pwd in test_passwords:
            result = verify_password(pwd, user.hashed_password)
            print(f"Testing '{pwd}': {result}")
    else:
        print("User 'Chandran' not found in database")

if __name__ == "__main__":
    test_password_hashing()
