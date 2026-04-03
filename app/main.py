from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from datetime import timedelta
from sqlalchemy import func
from sqlalchemy.orm import Session

from .database import engine, SessionLocal
from . import models, schemas
from .auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
    get_current_admin,
    get_db,
    ACCESS_TOKEN_EXPIRE_MINUTES,
)
from .ai import recommend

app = FastAPI(title="CartBuddy AI")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables
models.Base.metadata.create_all(bind=engine)


# ==================== AUTH ENDPOINTS ====================

@app.post("/auth/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """Register a new user or admin."""
    existing_user = db.query(models.User).filter(models.User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    db_user = models.User(
        name=user.name,
        email=user.email,
        password=hash_password(user.password),
        is_admin=user.is_admin,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@app.post("/auth/login", response_model=schemas.TokenResponse)
def login(credentials: schemas.UserLogin, db: Session = Depends(get_db)):
    """Login user or admin."""
    user = db.query(models.User).filter(models.User.email == credentials.email).first()
    
    if not user or not verify_password(credentials.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user,
    }


@app.get("/auth/me", response_model=schemas.UserResponse)
async def get_me(current_user: models.User = Depends(get_current_user)):
    """Get current user info."""
    return current_user


# ==================== ADMIN ENDPOINTS ====================

@app.post("/admin/products", response_model=schemas.ProductResponse)
async def create_product(
    product: schemas.ProductCreate,
    current_admin: models.User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Admin: Create a new product."""
    db_product = models.Product(
        name=product.name,
        price=product.price,
        category=product.category,
        image_url=product.image_url,
        quantity=product.quantity,
    )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


@app.get("/admin/products", response_model=list[schemas.ProductResponse])
def admin_get_products(
    current_admin: models.User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Admin: Get all products with current stock."""
    return db.query(models.Product).all()


@app.put("/admin/products/{product_id}", response_model=schemas.ProductResponse)
async def update_product(
    product_id: int,
    product_update: schemas.ProductUpdate,
    current_admin: models.User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Admin: Update product details."""
    db_product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    update_data = product_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_product, key, value)
    
    db.commit()
    db.refresh(db_product)
    return db_product


@app.delete("/admin/products/{product_id}")
async def delete_product(
    product_id: int,
    current_admin: models.User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Admin: Delete a product."""
    db_product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(db_product)
    db.commit()
    return {"message": "Product deleted"}


@app.get("/admin/orders", response_model=list[schemas.AdminOrderResponse])
def admin_get_orders(
    current_admin: models.User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Admin: Get all customer orders with user detail and order items."""
    orders = db.query(models.Order).all()
    output = []
    for o in orders:
        user = db.query(models.User).filter(models.User.id == o.user_id).first()
        items = []

        order_items = db.query(models.OrderItem).filter(models.OrderItem.order_id == o.id).all()
        for item in order_items:
            product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
            items.append({
                "id": item.id,
                "order_id": item.order_id,
                "product_id": item.product_id,
                "quantity": item.quantity,
                "unit_price": item.unit_price,
                "total_price": item.total_price,
            })

        output.append({
            "id": o.id,
            "user_id": o.user_id,
            "user_name": user.name if user else "Unknown",
            "total_price": o.total_price,
            "created_at": o.created_at,
            "items": items,
        })
    return output


@app.get("/admin/users", response_model=list[schemas.AdminUserResponse])
def admin_get_users(
    current_admin: models.User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Admin: list users."""
    users = db.query(models.User).all()
    return users


@app.put("/admin/users/{user_id}", response_model=schemas.AdminUserResponse)
def admin_update_user(
    user_id: int,
    user_update: schemas.UserUpdate,
    current_admin: models.User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Admin: update user info."""
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    update_data = user_update.dict(exclude_unset=True)
    if "password" in update_data and update_data["password"]:
        db_user.password = hash_password(update_data["password"])

    for key in ["name", "email", "is_admin"]:
        if key in update_data:
            setattr(db_user, key, update_data[key])

    db.commit()
    db.refresh(db_user)
    return db_user


@app.delete("/admin/users/{user_id}")
def admin_delete_user(
    user_id: int,
    current_admin: models.User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Admin: delete user."""
    if current_admin.id == user_id:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(db_user)
    db.commit()
    return {"message": "User deleted"}


@app.get("/admin/dashboard", response_model=schemas.AdminMetricsResponse)
def admin_dashboard(
    current_admin: models.User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Admin: Business analytics metrics."""
    total_products = db.query(models.Product).count()
    total_orders = db.query(models.Order).count()
    total_revenue = db.query(func.sum(models.Order.total_price)).scalar() or 0.0
    total_users = db.query(models.User).count()
    average_order_value = (total_revenue / total_orders) if total_orders > 0 else 0.0

    category_sales_raw = (
        db.query(
            models.Product.category,
            func.coalesce(func.sum(models.OrderItem.quantity), 0).label("total_quantity"),
            func.coalesce(func.sum(models.OrderItem.total_price), 0.0).label("total_revenue"),
        )
        .join(models.OrderItem, models.Product.id == models.OrderItem.product_id)
        .group_by(models.Product.category)
        .all()
    )

    category_sales = [
        {
            "category": row.category,
            "total_quantity": int(row.total_quantity),
            "total_revenue": float(row.total_revenue),
        }
        for row in category_sales_raw
    ]

    return {
        "total_products": total_products,
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "total_users": total_users,
        "average_order_value": average_order_value,
        "sales_by_category": category_sales,
    }


@app.get("/admin/recommendations")
def admin_get_recommendations(
    current_admin: models.User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Admin: Get AI recommendations - most bought products by customers."""
    orders = db.query(models.Order).all()
    
    if not orders:
        return {"most_bought": []}
    
    # Get order items to see what products are in orders
    product_counts = {}
    for order_id in [o.id for o in orders]:
        cart_items = db.query(models.Cart).filter(models.Cart.user_id == order_id).all()
        for item in cart_items:
            product_counts[item.product_id] = product_counts.get(item.product_id, 0) + item.quantity
    
    # Sort by quantity and return top products
    sorted_products = sorted(product_counts.items(), key=lambda x: x[1], reverse=True)
    
    result = []
    for product_id, count in sorted_products[:5]:  # Top 5
        product = db.query(models.Product).filter(models.Product.id == product_id).first()
        if product:
            result.append({
                "product_id": product.id,
                "product_name": product.name,
                "orders_count": count,
                "quantity_sold": count,
            })
    
    return {"most_bought": result}


# ==================== USER ENDPOINTS ====================

@app.get("/products", response_model=list[schemas.ProductResponse])
def get_products(db: Session = Depends(get_db)):
    """Get all available products."""
    return db.query(models.Product).filter(models.Product.quantity > 0).all()


@app.get("/products/{product_id}", response_model=schemas.ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get product details."""
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.get("/recommend/{product_id}")
def get_recommendation(product_id: int, db: Session = Depends(get_db)):
    """Get AI recommendations for a product."""
    return {
        "product_id": product_id,
        "recommended_items": recommend(product_id, db),
    }


# ==================== CART ENDPOINTS ====================

@app.post("/cart", response_model=schemas.CartResponse)
async def add_to_cart(
    cart: schemas.CartCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Add item to cart."""
    product = db.query(models.Product).filter(models.Product.id == cart.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    if product.quantity < cart.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    
    # Check if item already in cart
    existing = db.query(models.Cart).filter(
        models.Cart.user_id == current_user.id,
        models.Cart.product_id == cart.product_id,
    ).first()
    
    if existing:
        existing.quantity += cart.quantity
        db.commit()
        db.refresh(existing)
        return existing
    
    db_cart = models.Cart(
        user_id=current_user.id,
        product_id=cart.product_id,
        quantity=cart.quantity,
    )
    db.add(db_cart)
    db.commit()
    db.refresh(db_cart)
    return db_cart


@app.get("/cart", response_model=list[schemas.CartResponse])
async def get_cart(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get user's cart."""
    cart_items = db.query(models.Cart).filter(models.Cart.user_id == current_user.id).all()
    
    # Eagerly load product data
    result = []
    for item in cart_items:
        product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
        result.append({
            "id": item.id,
            "user_id": item.user_id,
            "product_id": item.product_id,
            "quantity": item.quantity,
            "product": product,
        })
    return result


@app.put("/cart/{cart_id}", response_model=schemas.CartResponse)
async def update_cart_item(
    cart_id: int,
    quantity: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update cart item quantity."""
    cart_item = db.query(models.Cart).filter(models.Cart.id == cart_id).first()
    if not cart_item or cart_item.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Cart item not found")
    
    if quantity <= 0:
        db.delete(cart_item)
        db.commit()
        raise HTTPException(status_code=200, detail="Item removed")
    
    product = db.query(models.Product).filter(models.Product.id == cart_item.product_id).first()
    if product.quantity < quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    
    cart_item.quantity = quantity
    db.commit()
    db.refresh(cart_item)
    return cart_item


@app.delete("/cart/{cart_id}")
async def remove_from_cart(
    cart_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Remove item from cart."""
    cart_item = db.query(models.Cart).filter(models.Cart.id == cart_id).first()
    if not cart_item or cart_item.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Cart item not found")
    
    db.delete(cart_item)
    db.commit()
    return {"message": "Item removed"}


# ==================== ORDER ENDPOINTS ====================

@app.post("/checkout", response_model=schemas.OrderResponse)
async def checkout(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Checkout and create order."""
    cart_items = db.query(models.Cart).filter(models.Cart.user_id == current_user.id).all()
    
    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")
    
    total = 0.0
    order = models.Order(user_id=current_user.id, total_price=0.0)
    db.add(order)
    db.flush()  # assign order.id

    for cart in cart_items:
        product = db.query(models.Product).filter(models.Product.id == cart.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {cart.product_id} not found")
        if product.quantity < cart.quantity:
            raise HTTPException(status_code=400, detail=f"Insufficient stock for {product.name}")

        line_total = product.price * cart.quantity
        total += line_total

        product.quantity -= cart.quantity

        order_item = models.OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=cart.quantity,
            unit_price=product.price,
            total_price=line_total,
        )
        db.add(order_item)

    order.total_price = total

    # Clear cart
    db.query(models.Cart).filter(models.Cart.user_id == current_user.id).delete()

    db.commit()
    db.refresh(order)
    return order


@app.get("/orders", response_model=list[schemas.OrderResponse])
async def get_orders(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get user's orders."""
    orders = db.query(models.Order).filter(models.Order.user_id == current_user.id).all()
    output = []
    for order in orders:
        items = []
        order_items = db.query(models.OrderItem).filter(models.OrderItem.order_id == order.id).all()
        for item in order_items:
            items.append({
                "id": item.id,
                "order_id": item.order_id,
                "product_id": item.product_id,
                "quantity": item.quantity,
                "unit_price": item.unit_price,
                "total_price": item.total_price,
            })
        output.append({
            "id": order.id,
            "user_id": order.user_id,
            "total_price": order.total_price,
            "created_at": order.created_at,
            "items": items,
        })

    return output


@app.get("/")
def home():
    """API status."""
    return {"message": "CartBuddy AI is running 🚀"}