#!/usr/bin/env python
"""HTTP test to verify backend has latest code"""

import requests
import json

API_URL = 'http://localhost:8000'

# Step 1: Login
print("=== Login ===")
resp = requests.post(f'{API_URL}/auth/login', json={
    'email': 'admin@example.com',
    'password': 'admin123'
})
print(f"Status: {resp.status_code}")
data = resp.json()
token = data['access_token']

# Decode to check format
from jose import jwt
try:
    decoded = jwt.get_unverified_claims(token)
    print(f"Token payload: {decoded}")
    print(f"'sub' type: {type(decoded.get('sub'))}")
    print(f"'sub' value: {decoded.get('sub')}")
except Exception as e:
    print(f"Error: {e}")

# Step 2: Try request
print("\n=== Try Protected Endpoint ===")
headers = {'Authorization': f'Bearer {token}'}
resp = requests.post(f'{API_URL}/admin/products',
    json={
        'name': 'Test2',
        'price': 50,
        'category': 'Test',
        'quantity': 5,
        'image_url': 'https://example.com/test.jpg'
    },
    headers=headers
)
print(f"Status: {resp.status_code}")
print(f"Response: {resp.text}")
