from app.repository.product_repo import find_product_in_database, find_seller_product_in_database, update_product_attributes_in_database, find_carts_in_database, find_seller_product_with_id, get_products, find_product_with_product_id, update_stock
from app.database_models.product_model import Products, UpdateProduct
from app.database_models.seller_model import Sellers
from app.database_models.order_model import CreateOrder
from app.database_models.user_model import Users

def test_product_not_found_in_database(session):
    result = find_product_in_database(1, session)

    assert result == None

def test_product_found_in_database(session):
    new_product = Products(
        name="Petroleum",
        price=500.0,
        colour="White",
        brand="Vaseline",
        description="This cream is very good for skin.",
        quantity=200,
        weight="100gm",
        seller_id=3
    )
    session.add(new_product)
    session.commit()
    session.refresh(new_product)

    result = find_product_in_database(new_product.id, session)

    assert result.name == "Petroleum"
    assert result.brand == "Vaseline"

def test_find_seller_product_in_database(session):
    result = find_seller_product_in_database(1, 5, session)

    assert result == None


def test_seller_product_find_in_database(session):
    new_seller = Sellers(
        name="Alia Sohail",
        age=30,
        phone_number="03123838448",
        city="London",
        email="aliasohial222@gmail.com",
        password="Hello1232"
    )

    session.add(new_seller)
    session.commit()
    session.refresh(new_seller)

    new_product = Products(
        name="Petroleum",
        price=500.0,
        colour="White",
        brand="Vaseline",
        description="This cream is very good for skin.",
        quantity=200,
        weight="100gm",
        seller_id=new_seller.id
    )
    session.add(new_product)
    session.commit()
    session.refresh(new_product)

    result = find_seller_product_in_database(1, 1, session)

    assert result is not None
    assert result.seller_id == new_seller.id
    assert result.id == new_product.id

def test_update_product_attributes(session):
    new_seller = Sellers(
        name="Alia Sohail",
        age=30,
        phone_number="03123838448",
        city="London",
        email="aliasohial222@gmail.com",
        password="Hello1232"
    )

    session.add(new_seller)
    session.commit()
    session.refresh(new_seller)
    
    new_product = Products(
        name="Petroleum",
        price=500.0,
        colour="White",
        brand="Vaseline",
        description="This cream is very good for skin.",
        quantity=200,
        weight="100gm",
        seller_id=new_seller.id
    )
    session.add(new_product)
    session.commit()
    session.refresh(new_product)

    product = UpdateProduct(
        price=520.0,
        quantity=100
    )

    product_update = product.model_dump(exclude_none=True)
    for key, value in product_update.items():
        setattr(new_product, key, value)

    result = update_product_attributes_in_database(new_product, session)

    assert result.price == 520.0
    assert result.name == "Petroleum"

def test_not_found_product_in_cart(session):
    result = find_carts_in_database(3, session)

    assert result == []

def test_not_find_seller_product_with_product_id(session):
    new_product = Products(
        name="Petroleum",
        price=500.0,
        colour="White",
        brand="Vaseline",
        description="This cream is very good for skin.",
        quantity=200,
        weight="100gm",
        seller_id=20
    )    

    session.add(new_product)
    session.commit()
    session.refresh(new_product)

    result = find_seller_product_with_id(new_product.id, 17, session)

    assert result == None

def test_find_seller_product_with_product_id(session):
    new_seller = Sellers(
        name="Alia Sohail",
        age=30,
        phone_number="03123838448",
        city="London",
        email="aliasohial222@gmail.com",
        password="Hello1232"
    )
    session.add(new_seller)
    session.commit()
    session.refresh(new_seller)

    new_product = Products(
        name="Petroleum",
        price=500.0,
        colour="White",
        brand="Vaseline",
        description="This cream is very good for skin.",
        quantity=200,
        weight="100gm",
        seller_id=new_seller.id
    )    

    session.add(new_product)
    session.commit()
    session.refresh(new_product)

    result = find_seller_product_with_id(new_product.id, new_product.seller_id, session)

    assert result.name == "Petroleum"
    assert result.price == 500.0

def test_get_products_successfully(session):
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
    session.add(product2)
    session.commit()
    session.refresh(product2)

    result = get_products("Winter Cream", session)

    product_name = [product.name for product in result]

    assert "Winter Cream" in product_name

def test_products_not_found(session):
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
    session.add(product2)
    session.commit()
    session.refresh(product2)

    result = get_products("Coolpaid", session)

    product_name = [product.name for product in result]

    assert [] == product_name

def test_product_not_find(session):
    result = find_product_with_product_id(2, session)
    assert result is None


def test_find_product_successfully(session):
    product = Products(
        name="Winter Cream",
        price=1900.0,
        colour="White",
        brand="Cerave",
        description="This cream is very good for skin.",
        quantity=500,
        weight="300gm",
        seller_id=8
    )  
    session.add(product)
    session.commit()
    session.refresh(product)

    result = find_product_with_product_id(product.id, session)

    assert result.id == product.id
    assert result.name == "Winter Cream"
    assert result.colour == "White"
    assert result.brand == "Cerave"

def test_update_product_successfully(session):
        product = Products(
            name="Winter Cream",
            price=1900.0,
            colour="White",
            brand="Cerave",
            description="This cream is very good for skin.",
            quantity=500,
            weight="300gm",
            seller_id=8
        )
        session.add(product)
        session.commit()
        session.refresh(product)

        order = CreateOrder(quantity=100)
        result = update_stock(product.id, order)

        session.execute(
        result.execution_options(
            synchronize_session=False
        )
    )
        session.commit()

        assert product.quantity == 400



