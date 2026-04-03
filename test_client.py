#!/usr/bin/env python
"""Test using TestClient from Starlette"""

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Step 1: Login
print("=== Step 1: Login ===")
response = client.post("/auth/login", json={
    "email": "admin@example.com",
    "password": "admin123"
})

print(f"Status: {response.status_code}")
data = response.json()
print(f"Response: {data.keys()}")

token = data['access_token']
print(f"Token: {token[:50]}...")

# Step 2: Try using the token
print("\n=== Step 2: Use Token for Protected Endpoint ===")
headers = {'Authorization': f'Bearer {token}'}
response = client.post("/admin/products",
    json={
        'name': 'Test Product',
        'price': 99.99,
        'category': 'Test',
        'quantity': 10,
        'image_url': 'https://example.com/image.jpg'
    },
    headers=headers
)

print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")
