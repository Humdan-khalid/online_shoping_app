from app.database_models.product_model import Products, UpdateProduct
from sqlmodel import Session, select, update
from app.database_models.cart_model import Cart
from app.database_models.order_model import CreateOrder

def product_save_in_database(product: Products, session: Session):
    session.add(product)
    session.commit()
    session.refresh(product)

def find_product_in_database(product_id: int, session: Session):
    db_product = session.exec(
        select(Products).where(
            Products.id == product_id
        )).first()

    return db_product

def find_seller_product_in_database(product_id: int, seller_id: int, session: Session):
    db_product = session.exec(
        select(Products).where(
            Products.id == product_id,
            Products.seller_id == seller_id
        )
    ).first()

    return db_product

def find_seller_products_in_database(seller_id: int, session: Session):
    db_products = session.exec(
        select(Products).where(
                Products.seller_id == seller_id
        )
    ).all()

    return db_products


def get_products(search: str, session: Session):
    return session.exec(select(Products).
                        where(Products.name.ilike(
                            f"%{search}%"
                        ))).all()


def find_seller_product_with_id(product_id: int, seller_id: int, session: Session):
    return session.exec(
                    select(Products).where(
                            Products.seller_id == seller_id, 
                            Products.id == product_id
                    )
    ).first()

def find_product_with_product_id(product_id: int, session: Session):
    return session.exec(
        select(Products).where(
            Products.id == product_id
        )
    ).first()

def find_carts_in_database(product_id: int, session: Session):
    return session.exec(
        select(Cart).where(
        Cart.product_id == product_id)
        ).all()

def update_product_attributes_in_database(product: UpdateProduct, session: Session):
    session.commit()
    return product

def update_stock(product_id: int, new_order: CreateOrder):
    return (
        update(Products)
            .where(
                Products.id == product_id,
                Products.quantity >= new_order.quantity
            )
            .values(
                quantity=Products.quantity - new_order.quantity
            )
        )