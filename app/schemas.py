from pydantic import BaseModel
from datetime import datetime
from typing import Optional


# User Schemas
class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    is_admin: bool = False


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    is_admin: bool

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    is_admin: Optional[bool] = None
    password: Optional[str] = None


class AdminUserResponse(BaseModel):
    id: int
    name: str
    email: str
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# Product Schemas
class ProductCreate(BaseModel):
    name: str
    price: float
    category: str
    image_url: Optional[str] = None
    quantity: int = 0


class ProductResponse(BaseModel):
    id: int
    name: str
    price: float
    category: str
    image_url: Optional[str] = None
    quantity: int

    class Config:
        from_attributes = True


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = None
    category: Optional[str] = None
    image_url: Optional[str] = None
    quantity: Optional[int] = None


# Cart Schemas
class CartCreate(BaseModel):
    product_id: int
    quantity: int


class CartResponse(BaseModel):
    id: int
    user_id: int
    product_id: int
    quantity: int
    product: ProductResponse = None

    class Config:
        from_attributes = True


# Order Schemas
class OrderItemResponse(BaseModel):
    id: int
    order_id: int
    product_id: int
    quantity: int
    unit_price: float
    total_price: float

    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    id: int
    user_id: int
    total_price: float
    created_at: datetime
    items: list[OrderItemResponse] = []

    class Config:
        from_attributes = True


class AdminOrderResponse(BaseModel):
    id: int
    user_id: int
    user_name: str
    total_price: float
    created_at: datetime
    items: list[OrderItemResponse] = []

    class Config:
        from_attributes = True


class CategorySales(BaseModel):
    category: str
    total_quantity: int
    total_revenue: float


class AdminMetricsResponse(BaseModel):
    total_products: int
    total_orders: int
    total_revenue: float
    total_users: int
    average_order_value: float
    sales_by_category: list[CategorySales] = []
