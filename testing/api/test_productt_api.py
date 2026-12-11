from app.database_models.product_model import Products
from app.database_models.seller_model import Sellers
from app.database_models.product_model import Products
from app.database_models.order_model import CreateOrder
from app.database_models.user_model import Users
from app.repository.seller_repo import seller_data_save_in_database
from unittest.mock import patch
from app.core import exceptions

def test_create_new_product_successfully(client, seller, session):
    new_seller = Sellers(
        name="Hamdan",
        age=22,
        city="Karachi",
        phone_number="03192930393",
        email="hamdankhalid663@gmail.com",
        password="Bismillah2830"
    )
    session.add(new_seller)
    session.commit()
    session.refresh(new_seller)

    new_product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        quantity=1
    )

    data = client.post("/product", json=new_product.model_dump(mode="json"),
                        headers={"Authorization": f"Bearer {seller}"}
    )
    
    result = data.json()

    assert data.status_code == 201

    assert result["name"] == "Hand free"

def test_delete_product_unauthorized_seller(client, seller):  
    data = client.delete(f"/product/1",
                            headers={"Authorization": f"Bearer {seller}"}
                            )
    result = data.json()
    assert data.status_code == 401
    assert result["detail"] == "Unauthorized Seller!"

def test_delete_product_product_not_found(session, seller, client):
    new_seller = Sellers(
        name="Hamdan",
        age=22,
        city="Karachi",
        phone_number="03192930393",
        email="hamdankhalid663@gmail.com",
        password="Bismillah2830"
    )
    session.add(new_seller)
    session.commit()
    session.refresh(new_seller)

    data = client.delete(f"/product/5",
                         headers={"Authorization": f"Bearer {seller}"})

    result = data.json()
    assert data.status_code == 404
    assert result["detail"] == "Product not found!"


def test_delete_product_seller_product_not_found(session, seller, client):
    new_seller = Sellers(
        name="Hamdan",
        age=22,
        city="Karachi",
        phone_number="03192930393",
        email="hamdankhalid663@gmail.com",
        password="Bismillah2830"
    )
    session.add(new_seller)
    session.commit()
    session.refresh(new_seller)

    new_product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        seller_id=10,
        description="This hand free sound is very smooth and soft.",
        quantity=1
    )

    session.add(new_product)
    session.commit()
    session.refresh(new_product)

    data = client.delete(f"/product/{new_product.id}",
                         headers={"Authorization": f"Bearer {seller}"})

    result = data.json()
    assert data.status_code == 403
    assert result["detail"] == "Seller Product not found!"

def test_delete_product_already_deactivate(session, seller, client):
    new_seller = Sellers(
        name="Hamdan",
        age=22,
        city="Karachi",
        phone_number="03192930393",
        email="hamdankhalid663@gmail.com",
        password="Bismillah2830"
    )
    session.add(new_seller)
    session.commit()
    session.refresh(new_seller)

    new_product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        seller_id=new_seller.id,
        description="This hand free sound is very smooth and soft.",
        quantity=1,
        status="Not Available"
    )

    session.add(new_product)
    session.commit()
    session.refresh(new_product)

    data = client.delete(f"/product/{new_product.id}",
                         headers={"Authorization": f"Bearer {seller}"})

    result = data.json()
    assert data.status_code == 404
    assert result["detail"] == "Product already deleted!"


def test_delete_product_successfully(session, seller, client):
    new_seller = Sellers(
        name="Hamdan",
        age=22,
        city="Karachi",
        phone_number="03192930393",
        email="hamdankhalid663@gmail.com",
        password="Bismillah2830"
    )
    session.add(new_seller)
    session.commit()
    session.refresh(new_seller)

    new_product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        seller_id=new_seller.id,
        description="This hand free sound is very smooth and soft.",
        quantity=new_seller.id
    )

    session.add(new_product)
    session.commit()
    session.refresh(new_product)

    data = client.delete(f"/product/{new_product.id}",
                         params={"product_id":new_product.id},
                         headers={"Authorization": f"Bearer {seller}"})

    result = data.json()
    assert data.status_code == 200
    assert result["message"] == "Product successfully deleted."

def test_get_seller_products_with_unauthorized_seller(client, seller):
    data = client.get("/seller-products",
                        headers={"Authorization": f"Bearer {seller}"})

    result = data.json()
    assert data.status_code == 401
    assert result["detail"] == "Unauthorized Seller!"

def test_get_seller_products_with_seller_products_not_found(client, seller, session):
    new_seller = Sellers(
        name="Hamdan",
        age=22,
        city="Karachi",
        phone_number="03192930393",
        email="hamdankhalid663@gmail.com",
        password="Bismillah2830"
    )
    session.add(new_seller)
    session.commit()
    session.refresh(new_seller)

    data = client.get("/seller-products",
                      headers={"Authorization": f"Bearer {seller}"})

    result = data.json()
    assert data.status_code == 403
    assert result["detail"] == "Seller Product not found!"

def test_get_seller_products_successfully(seller, client, session):
    new_seller = Sellers(
        name="Hamdan",
        age=22,
        city="Karachi",
        phone_number="03192930393",
        email="hamdankhalid663@gmail.com",
        password="Bismillah2830"
    )
    session.add(new_seller)
    session.commit()
    session.refresh(new_seller)

    new_product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        seller_id=new_seller.id,
        description="This hand free sound is very smooth and soft.",
        quantity=new_seller.id
    )

    session.add(new_product)
    session.commit()
    session.refresh(new_product)

    data = client.get("/seller-products",
                      headers={"Authorization": f"Bearer {seller}"})
    result = data.json()

    assert data.status_code == 200
    assert result["products"][0]["name"] == "Hand free"
    assert result["products"][0]["price"] == 500

def test_find_seller_product_but_unauthorized_seller(client, seller):
    data = client.get("/seller-product/3",
                        headers={"Authorization": f"Bearer {seller}"})

    result = data.json()
    assert data.status_code == 401
    assert result["detail"] == "Unauthorized Seller!"

def test_find_seller_product_but_seller_product_not_found(client, seller, session):
    new_seller = Sellers(
        name="Hamdan",
        age=22,
        city="Karachi",
        phone_number="03192930393",
        email="hamdankhalid663@gmail.com",
        password="Bismillah2830"
    )
    session.add(new_seller)
    session.commit()
    session.refresh(new_seller)
    
    data = client.get("/seller-product/3",
                        headers={"Authorization": f"Bearer {seller}"})

    result = data.json()
    assert data.status_code == 403
    assert result["detail"] == "Seller Product not found!"

def test_find_seller_product_successfully(client, seller, session):
    new_seller = Sellers(
        name="Hamdan",
        age=22,
        city="Karachi",
        phone_number="03192930393",
        email="hamdankhalid663@gmail.com",
        password="Bismillah2830"
    )
    session.add(new_seller)
    session.commit()
    session.refresh(new_seller)

    new_product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        seller_id=new_seller.id,
        description="This hand free sound is very smooth and soft.",
        quantity=new_seller.id
    )

    session.add(new_product)
    session.commit()
    session.refresh(new_product)
    
    data = client.get(f"/seller-product/{new_product.id}",
                        headers={"Authorization": f"Bearer {seller}"})

    result = data.json()
    assert data.status_code == 200
    assert result["product"]["name"] == "Hand free"
    assert result["product"]["price"] == 500
    assert result["product"]["weight"] == "0.10gm"
    assert result["product"]["description"] == "This hand free sound is very smooth and soft."

def test_search_product_not_found(client):
    data = client.get("/search-product", params={"search":"Bread"})
    result = data.json()
    assert data.status_code == 404
    assert result["detail"] == "Product not found!"


def test_search_product_successfully(client, session):
    product1 = Products(
        name="Petroleum Cream",
        price=500.0,
        colour="White",
        brand="Vaseline",
        description="This cream is very good for skin.",
        quantity=200,
        weight="400gm",
        seller_id=2
    )
    session.add(product1)
    session.commit()
    session.refresh(product1)

    product2 = Products(
        name="Winter Cream",
        price=1900.0,
        colour="White",
        brand="Cerave",
        description="This cream is very good for skin.",
        quantity=500,
        weight="300gm",
        seller_id=8
    )  
    session.add_all([product1, product2])
    session.commit()
    session.refresh(product2)
    
    result = client.get("/search-product", params={"search":"Cream"})
    products = result.json()["products"]

    assert result.status_code == 200
    assert len(products) == 2
    product_names = [product["name"] for product in products]

    assert set(product_names) == {
        "Petroleum Cream",
        "Winter Cream"
    }

def test_create_order_fails_user_not_found(client, user):
    create_order = CreateOrder(
        quantity=1
    )

    result = client.post(
        f"/buy-now/3", 
        json=create_order.model_dump(mode="json"),
        headers={"Authorization": f"Bearer {user}"}
        )

    data = result.json()

    print("Dataa", data)
    assert result.status_code == 401
    assert data["detail"] == "Unauthorized User!"

def test_create_order_fails_product_not_found(user, client, session):
    new_user = Users(
        name="Hamdan",
        age=22,
        city="Karachi",
        phone_number="03192930393",
        email="hamdan@gmail.com",
        password="Bismillah2830"
    )

    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    order = CreateOrder(
        quantity=1
    )

    data = client.post("/buy-now/34",
                        json=order.model_dump(),
                        headers={"Authorization": f"Bearer {user}"})

    result = data.json()

    assert data.status_code == 404
    assert result["detail"] == "Product not found!"

def test_create_order_fails_invalid_quantity(client, session, user):
    new_user = Users(
        name="Hamdan",
        age=22,
        city="Karachi",
        phone_number="03192930393",
        email="hamdan@gmail.com",
        password="Bismillah2830"
    )

    new_product = Products(
        name="Winter Cream",
        price=1900.0,
        colour="White",
        brand="Cerave",
        description="This cream is very good for skin.",
        quantity=500,
        weight="300gm",
        seller_id=8
    )

    session.add_all([new_user, new_product])
    session.commit()
    session.refresh(new_user)
    session.refresh(new_product)

    new_order = CreateOrder(
        quantity=0
    )

    response = client.post(f"/buy-now/{new_product.id}",
                           json=new_order.model_dump(),
                           headers={"Authorization": f"Bearer {user}"})

    message = response.json()

    assert response.status_code == 409
    assert message["detail"] == "Invalid Quantity!"

def test_create_order_fails_db_quantity0(client, session, user):
    new_user = Users(
        name="Hamdan",
        age=22,
        city="Karachi",
        phone_number="03192930393",
        email="hamdan@gmail.com",
        password="Bismillah2830"
    )

    new_product = Products(
        name="Winter Cream",
        price=1900.0,
        colour="White",
        brand="Cerave",
        description="This cream is very good for skin.",
        quantity=0,
        weight="300gm",
        seller_id=8
    )

    session.add_all([new_user, new_product])
    session.commit()
    session.refresh(new_user)
    session.refresh(new_product)

    new_order = CreateOrder(
        quantity=2
    )

    response = client.post(f"/buy-now/{new_product.id}",
                           json=new_order.model_dump(),
                           headers={"Authorization": f"Bearer {user}"})

    message = response.json()
    assert response.status_code == 409
    assert message["detail"] == "Product is out of stock!"

def test_create_order_fails_when_requested_quantity_exceeds_available_stock(client, session, user):
    new_user = Users(
        name="Hamdan",
        age=22,
        city="Karachi",
        phone_number="03192930393",
        email="hamdan@gmail.com",
        password="Bismillah2830"
    )

    new_product = Products(
        name="Winter Cream",
        price=1900.0,
        colour="White",
        brand="Cerave",
        description="This cream is very good for skin.",
        quantity=10,
        weight="300gm",
        seller_id=8
    )

    session.add_all([new_user, new_product])
    session.commit()
    session.refresh(new_user)
    session.refresh(new_product)

    new_order = CreateOrder(
        quantity=15
    )

    response = client.post(f"/buy-now/{new_product.id}",
                           json=new_order.model_dump(),
                           headers={"Authorization": f"Bearer {user}"})

    message = response.json()
    assert response.status_code == 409
    assert message["detail"] == "Requested quantity exceeds available stock!"

def test_create_order_successfully(client, session, user):
    new_user = Users(
        name="Hamdan",
        age=22,
        city="Karachi",
        phone_number="03192930393",
        email="hamdan@gmail.com",
        password="Bismillah2830"
    )

    new_product = Products(
        name="Winter Cream",
        price=1900.0,
        colour="White",
        brand="Cerave",
        description="This cream is very good for skin.",
        quantity=10,
        weight="300gm",
        seller_id=8
    )

    session.add_all([new_user, new_product])
    session.commit()
    session.refresh(new_user)
    session.refresh(new_product)

    new_order = CreateOrder(
        quantity=5
    )

    response = client.post(f"/buy-now/{new_product.id}",
                           json=new_order.model_dump(),
                           headers={"Authorization": f"Bearer {user}"})

    message = response.json()
    assert response.status_code == 201
    assert message["message"] == "your order submited successfully"

def test_create_order_fails_when_stock_update_conflict(client, session, user):
    new_user = Users(
        name="Hamdan",
        age=22,
        city="Karachi",
        phone_number="03192930393",
        email="hamdan@gmail.com",
        password="Bismillah2830"
    )

    new_product = Products(
        name="Winter Cream",
        price=1900.0,
        colour="White",
        brand="Cerave",
        description="This cream is very good for skin.",
        quantity=10,
        weight="300gm",
        seller_id=8
    )

    session.add_all([new_user, new_product])
    session.commit()
    session.refresh(new_user)
    session.refresh(new_product)

    new_order = CreateOrder(
        quantity=5
    )

    with patch("app.api.product_api.create_product_order",
               side_effect=exceptions.StockUpdateConflict):


        response = client.post(f"/buy-now/{new_product.id}",
                           json=new_order.model_dump(),
                           headers={"Authorization": f"Bearer {user}"})

    message = response.json()
    
    assert response.status_code == 409
    assert message["detail"] == "Stock availability changed. Please try again!"