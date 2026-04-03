#!/usr/bin/env python
"""Debug token issue"""

import requests
import json
from jose import jwt

API_URL = 'http://localhost:8000'

# Step 1: Login
print("=== Step 1: Login ===")
resp = requests.post(f'{API_URL}/auth/login', json={
    'email': 'admin@example.com',
    'password': 'admin123'
})

print(f"Status: {resp.status_code}")
data = resp.json()
print(f"Response keys: {data.keys()}")

token = data['access_token']
print(f"Token: {token[:50]}...")
print(f"Token type: {type(token)}")

# Decode the token to see what's in it
try:
    # Without verification, just to see the payload
    decoded = jwt.get_unverified_claims(token)
    print(f"Token payload: {decoded}")
except Exception as e:
    print(f"Could not decode: {e}")

# Step 2: Try using the token
print("\n=== Step 2: Use Token for Protected Endpoint ===")
headers = {'Authorization': f'Bearer {token}'}
print(f"Headers: {headers}")
print(f"Authorization header: {headers['Authorization']}")

resp = requests.post(f'{API_URL}/admin/products',
    json={
        'name': 'Test Product',
        'price': 99.99,
        'category': 'Test',
        'quantity': 10,
        'image_url': 'https://example.com/image.jpg'
    },
    headers=headers
)

print(f"Status: {resp.status_code}")
print(f"Response: {resp.text}")
