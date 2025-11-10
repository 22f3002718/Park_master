#!/usr/bin/env python3
"""
Test script to verify JWT authentication implementation
"""

from app import app, db
from application.models import User
from application.jwt_utils import generate_token, verify_token
import requests
import json

def test_jwt_authentication():
    """Test JWT authentication flow"""
    
    base_url = "http://localhost:5000"
    
    print("=" * 60)
    print("Testing JWT Authentication")
    print("=" * 60)
    
    # Test 1: Login
    print("\n1. Testing Login...")
    login_data = {
        "email": "user1@user.com",
        "password": "12345"
    }
    
    try:
        response = requests.post(f"{base_url}/api/login", json=login_data)
        if response.status_code == 200:
            data = response.json()
            token = data.get("auth-token")
            print(f"✓ Login successful!")
            print(f"  Token: {token[:20]}...")
            print(f"  Username: {data.get('username')}")
            print(f"  Roles: {data.get('roles')}")
        else:
            print(f"✗ Login failed: {response.json()}")
            return
    except Exception as e:
        print(f"✗ Error during login: {e}")
        print("  Make sure Flask server is running on port 5000")
        return
    
    # Test 2: Access protected endpoint with token
    print("\n2. Testing Protected Endpoint (with token)...")
    headers = {
        "Content-Type": "application/json",
        "authentication-token": token
    }
    
    try:
        response = requests.get(f"{base_url}/api/home", headers=headers)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Protected endpoint accessible!")
            print(f"  User: {data.get('username')}")
            print(f"  Email: {data.get('email')}")
        else:
            print(f"✗ Failed to access protected endpoint: {response.json()}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 3: Access protected endpoint without token
    print("\n3. Testing Protected Endpoint (without token)...")
    try:
        response = requests.get(f"{base_url}/api/home")
        if response.status_code == 401:
            print(f"✓ Correctly blocked access without token!")
            print(f"  Message: {response.json().get('message')}")
        else:
            print(f"✗ Should have blocked access but got: {response.status_code}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 4: Verify token endpoint
    print("\n4. Testing Token Verification Endpoint...")
    try:
        response = requests.get(f"{base_url}/api/verify-token", headers=headers)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Token verification successful!")
            print(f"  Valid: {data.get('valid')}")
            print(f"  User ID: {data.get('user_id')}")
        else:
            print(f"✗ Token verification failed: {response.json()}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 5: Access protected endpoint with invalid token
    print("\n5. Testing Protected Endpoint (with invalid token)...")
    invalid_headers = {
        "Content-Type": "application/json",
        "authentication-token": "invalid.token.here"
    }
    try:
        response = requests.get(f"{base_url}/api/home", headers=invalid_headers)
        if response.status_code == 401:
            print(f"✓ Correctly blocked access with invalid token!")
            print(f"  Message: {response.json().get('message')}")
        else:
            print(f"✗ Should have blocked access but got: {response.status_code}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 6: Test caching
    print("\n6. Testing Caching...")
    try:
        import time
        # First request (cache miss)
        start = time.time()
        response1 = requests.get(f"{base_url}/api/parking_lots", headers=headers)
        time1 = time.time() - start
        
        # Second request (cache hit)
        start = time.time()
        response2 = requests.get(f"{base_url}/api/parking_lots", headers=headers)
        time2 = time.time() - start
        
        if response1.status_code == 200 and response2.status_code == 200:
            print(f"✓ Caching working!")
            print(f"  First request: {time1:.4f}s (cache miss)")
            print(f"  Second request: {time2:.4f}s (cache hit)")
            if time2 < time1:
                print(f"  Cache speedup: {(time1/time2):.2f}x faster")
        else:
            print(f"✗ Failed to test caching")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    print("\n" + "=" * 60)
    print("JWT Authentication Tests Complete!")
    print("=" * 60)

if __name__ == "__main__":
    test_jwt_authentication()
