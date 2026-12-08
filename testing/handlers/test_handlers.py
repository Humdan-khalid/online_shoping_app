import json
from app.core.handlers import database_error_handler
from app.core import exceptions
from app.database_models.product_model import Products, UpdateProduct
from app.database_models.seller_model import Sellers
import pytest
from app.services.product_service import create_new_product
from app.utils.password_hash import create_hash_password
from app.services.product_service import update_product_attributes

def test_database_error_handler():

    response = database_error_handler(
        request=None,
        exc=exceptions.DatabaseError("Database failed")
    )

    assert response.status_code == 500

    assert json.loads(response.body) == {
        "detail": "Internal Server error!"
    }

def test_create_product_when_seller_unauthorized(seller, client):
    new_product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        quantity=1
    )

    data = client.post(
        "/product",
        json=new_product.model_dump(mode="json"),
        headers={
            "Authorization": f"Bearer {seller}"
        }
        )

    result=data.json()

    assert data.status_code == 401
    assert result["detail"] == "Unauthorized Seller!"

def test_update_product_unauthorized_seller(client, seller):
    product_update = UpdateProduct(
        price=520.0,
        quantity=100
    )

    data = client.patch(
        "/product/3",
        json=product_update.model_dump(),
        headers={
            "Authorization": f"Bearer {seller}"
        })

    result = data.json()
    
    
    assert data.status_code == 401    
    assert result["detail"] == "Unauthorized Seller!"

def test_update_product_but_product_not_found(client, seller, session):
    new_seller = Sellers(
        name="Hamdan Khalid",
        age=20,
        phone_number="03190286038",
        city="Karachi",
        email="hamdankhalid663@gmail.com",
        password=create_hash_password("Bismillah2830")
    )
    session.add(new_seller)
    session.commit()
    session.refresh(new_seller)

    product_update = UpdateProduct(
        price=520.0,
        quantity=100
    )

    data = client.patch(
        "/product/3",
        json=product_update.model_dump(),
        headers={"Authorization":f"Bearer {seller}"}
    )

    result = data.json()

    assert data.status_code == 404
    assert result["detail"] == "Product not found!"

def test_update_product_but_seller_product_not_found(session):
    new_seller = Sellers(
        name="jibran",
        age=30,
        phone_number="03283737372",
        city="Karachi",
        email="jibran277@gmail.com",
        password=create_hash_password("Bismillah2830")
    )
    session.add(new_seller)
    session.commit()
    session.refresh(new_seller)

    product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        seller_id=3,
        quantity=1
    )

    session.add(product)
    session.commit()
    session.refresh(product)

    seller = {
        "id": 1,
        "email": "jibran277@gmail.com"
    }

    product_update = UpdateProduct(
        price=520.0,
        quantity=100
    )

    with pytest.raises(exceptions.SellerProductNotFound):
        update_product_attributes(product.id, product_update, seller, session)