#!/usr/bin/env python
"""Comprehensive API test for CartBuddy AI"""

import requests
import json

API_URL = 'http://localhost:8000'
admin_token = None
customer_token = None

def test_health():
    """Test if API is running"""
    print("\n[TEST 1] API Health Check")
    try:
        resp = requests.get(f'{API_URL}/')
        print(f"✓ API Running: {resp.json()}")
        return True
    except Exception as e:
        print(f"✗ API ERROR: {e}")
        return False

def test_admin_login():
    """Test admin login"""
    global admin_token
    print("\n[TEST 2] Admin Login")
    try:
        resp = requests.post(f'{API_URL}/auth/login', json={
            'email': 'admin@example.com',
            'password': 'admin123'
        })
        if resp.status_code == 200:
            data = resp.json()
            admin_token = data['access_token']
            print(f"✓ Admin Login Success")
            print(f"  User: {data['user']['name']} | Admin: {data['user']['is_admin']}")
            return True
        else:
            print(f"✗ Login Failed ({resp.status_code}): {resp.text}")
            return False
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False

def test_customer_login():
    """Test customer login"""
    global customer_token
    print("\n[TEST 3] Customer Login")
    try:
        resp = requests.post(f'{API_URL}/auth/login', json={
            'email': 'user@example.com',
            'password': 'user123'
        })
        if resp.status_code == 200:
            data = resp.json()
            customer_token = data['access_token']
            print(f"✓ Customer Login Success")
            print(f"  User: {data['user']['name']} | Admin: {data['user']['is_admin']}")
            return True
        else:
            print(f"✗ Login Failed ({resp.status_code}): {resp.text}")
            return False
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False

def test_get_products():
    """Test getting products"""
    print("\n[TEST 4] Get Products (Public)")
    try:
        resp = requests.get(f'{API_URL}/products')
        if resp.status_code == 200:
            products = resp.json()
            print(f"✓ Products Retrieved: {len(products)} products")
            for p in products[:3]:
                print(f"  - {p['name']} (${p['price']}) | Stock: {p['quantity']}")
            return True
        else:
            print(f"✗ Error: {resp.status_code}")
            return False
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False

def test_admin_create_product():
    """Test admin creating product"""
    print("\n[TEST 5] Admin - Create Product")
    try:
        if not admin_token:
            print("✗ SKIP: No admin token")
            return False
        headers = {'Authorization': f'Bearer {admin_token}'}
        resp = requests.post(f'{API_URL}/admin/products', 
            json={
                'name': 'Test Sneakers',
                'price': 89.99,
                'category': 'Footwear',
                'quantity': 15,
                'image_url': 'https://via.placeholder.com/300'
            },
            headers=headers
        )
        if resp.status_code == 200:
            product = resp.json()
            print(f"✓ Product Created: {product['name']} (ID: {product['id']})")
            return True
        else:
            print(f"✗ Error ({resp.status_code}): {resp.text}")
            return False
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False

def test_customer_add_cart():
    """Test customer adding to cart"""
    print("\n[TEST 6] Customer - Add to Cart")
    try:
        if not customer_token:
            print("✗ SKIP: No customer token")
            return False
        headers = {'Authorization': f'Bearer {customer_token}'}
        resp = requests.post(f'{API_URL}/cart',
            json={'product_id': 1, 'quantity': 2},
            headers=headers
        )
        if resp.status_code == 200:
            print(f"✓ Item Added to Cart")
            cart_item = resp.json()
            print(f"  Product {cart_item['product_id']}: {cart_item['quantity']} units")
            return True
        else:
            print(f"✗ Error ({resp.status_code}): {resp.text}")
            return False
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False

def test_customer_get_cart():
    """Test customer viewing cart"""
    print("\n[TEST 7] Customer - View Cart")
    try:
        if not customer_token:
            print("✗ SKIP: No customer token")
            return False
        headers = {'Authorization': f'Bearer {customer_token}'}
        resp = requests.get(f'{API_URL}/cart', headers=headers)
        if resp.status_code == 200:
            cart = resp.json()
            print(f"✓ Cart Retrieved: {len(cart)} items")
            for item in cart:
                print(f"  - Product {item['product_id']}: {item['quantity']} units")
            return True
        else:
            print(f"✗ Error ({resp.status_code}): {resp.text}")
            return False
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False

def test_recommendations():
    """Test product recommendations"""
    print("\n[TEST 8] Get Recommendations")
    try:
        resp = requests.get(f'{API_URL}/recommend/1')
        if resp.status_code == 200:
            data = resp.json()
            print(f"✓ Recommendations Retrieved")
            print(f"  Product {data['product_id']}: {len(data['recommended_items'])} recommendations")
            if data['recommended_items']:
                for item in data['recommended_items'][:2]:
                    print(f"    - {item['name']} (${item['price']})")
            return True
        else:
            print(f"✗ Error ({resp.status_code}): {resp.text}")
            return False
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False

def test_admin_get_orders():
    """Test admin viewing orders"""
    print("\n[TEST 9] Admin - View Orders")
    try:
        if not admin_token:
            print("✗ SKIP: No admin token")
            return False
        headers = {'Authorization': f'Bearer {admin_token}'}
        resp = requests.get(f'{API_URL}/admin/orders', headers=headers)
        if resp.status_code == 200:
            orders = resp.json()
            print(f"✓ Admin Orders Retrieved: {len(orders)} orders")
            return True
        else:
            print(f"✗ Error ({resp.status_code}): {resp.text}")
            return False
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False

def test_checkout():
    """Test customer checkout"""
    print("\n[TEST 10] Customer - Checkout")
    try:
        if not customer_token:
            print("✗ SKIP: No customer token")
            return False
        headers = {'Authorization': f'Bearer {customer_token}'}
        resp = requests.post(f'{API_URL}/checkout', headers=headers)
        if resp.status_code == 200:
            order = resp.json()
            print(f"✓ Order Created (ID: {order['id']})")
            print(f"  Total: ${order['total_price']}")
            return True
        else:
            print(f"✗ Error ({resp.status_code}): {resp.text}")
            return False
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False

if __name__ == '__main__':
    print("="*80)
    print("CARTBUDDY AI - COMPREHENSIVE API TEST")
    print("="*80)
    
    test_health()
    test_admin_login()
    test_customer_login()
    test_get_products()
    test_admin_create_product()
    test_customer_add_cart()
    test_customer_get_cart()
    test_recommendations()
    test_admin_get_orders()
    test_checkout()
    
    print("\n" + "="*80)
    print("TEST COMPLETE")
    print("="*80)
