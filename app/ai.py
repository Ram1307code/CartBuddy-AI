from .database import SessionLocal
from . import models


def recommend(product_id: int, db):
    """
    Recommend products based on category and price similarity.
    """
    try:
        # Get the target product
        target_product = db.query(models.Product).filter(
            models.Product.id == product_id
        ).first()
        
        if not target_product:
            return []
        
        # Find products in the same category (excluding the target product)
        similar_products = db.query(models.Product).filter(
            models.Product.category == target_product.category,
            models.Product.id != product_id,
            models.Product.quantity > 0
        ).all()
        
        # If few results, expand search to similar price range
        if len(similar_products) < 3:
            price_min = target_product.price * 0.7
            price_max = target_product.price * 1.3
            
            similar_products = db.query(models.Product).filter(
                models.Product.price >= price_min,
                models.Product.price <= price_max,
                models.Product.id != product_id,
                models.Product.quantity > 0
            ).limit(5).all()
        
        # Return product data
        return [
            {
                "id": product.id,
                "name": product.name,
                "price": product.price,
                "category": product.category,
                "image_url": product.image_url,
                "quantity": product.quantity,
            }
            for product in similar_products
        ]
    
    except Exception:
        return []