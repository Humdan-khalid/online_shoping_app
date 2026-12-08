from app.services.product_service import create_new_product, update_product_attributes, deactivate_seller_product, find_seller_products, find_seller_product, user_search_products, create_product_order
import pytest
from app.core import exceptions
from app.database_models.seller_model import Sellers
from app.database_models.product_model import Products, UpdateProduct
from app.utils.password_hash import create_hash_password
from unittest.mock import patch
from sqlalchemy.exc import SQLAlchemyError
from app.database_models.order_model import CreateOrder
from app.database_models.user_model import Users

def test_create_new_product_database_error(session):
    seller = Sellers(
        name="Hamdan Khalid",
        age=20,
        phone_number="03190286038",
        city="Karachi",
        email="hamdankhalid663@gmail.com",
        password=create_hash_password("Bismillah2830")
    )

    session.add(seller)
    session.commit()
    session.refresh(seller)

    seller_login = {
        "id":1,
        "email":"hamdankhalid663@gmail.com",
        "password":("Bismillah2830")
    }

    new_product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        quantity=1
    )

    with patch("app.services.product_service.product_save_in_database",
               side_effect=SQLAlchemyError):
        with pytest.raises(exceptions.DatabaseError):
            create_new_product(new_product, session, seller_login)


def test_product_created_successfully(session):
    seller = Sellers(
        name="Hamdan Khalid",
        age=20,
        phone_number="03190286038",
        city="Karachi",
        email="hamdankhalid663@gmail.com",
        password=create_hash_password("Bismillah2830")
    )

    session.add(seller)
    session.commit()
    session.refresh(seller)

    seller_login = {
        "id":1,
        "email":"hamdankhalid663@gmail.com",
        "password":("Bismillah2830")
    }

    new_product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        quantity=1
    )

    result = create_new_product(new_product, session, seller_login)

    assert result.name == "Hand free" 
    assert result.quantity == 1

def test_product_update_unauthorized_seller_error(session):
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

    seller = new_seller.model_dump()

    product = UpdateProduct(
        price=520.0,
        quantity=100
    )

    with patch(
        "app.services.product_service.get_seller_from_token",
        return_value=None
    ):
        with pytest.raises(exceptions.UnauthorizedSeller):
            update_product_attributes(1, product, seller, session)

def test_product_update_but_product_not_found(session):
    seller = Sellers(
        name="Hamdan Khalid",
        age=20,
        phone_number="03190286038",
        city="Karachi",
        email="hamdankhalid663@gmail.com",
        password=create_hash_password("Bismillah2830")
    )
    session.add(seller)
    session.commit()
    session.refresh(seller)

    seller_conv_dict = seller.model_dump()

    product = UpdateProduct(
        price=520.0,
        quantity=100
    )

    with pytest.raises(exceptions.ProductNotFound):
            update_product_attributes(4, product, seller_conv_dict, session)

def test_update_product_but_seller_product_not_found(session):
    seller1 = Sellers(
        name="Hamdan Khalid",
        age=20,
        phone_number="03190286038",
        city="Karachi",
        email="hamdankhalid663@gmail.com",
        password=create_hash_password("Bismillah2830")
    )
    session.add(seller1)
    session.commit()
    session.refresh(seller1)

    seller_dict = seller1.model_dump()

    seller2 = Sellers(
        name="Behroz Kareem",
        age=50,
        phone_number="03238283737",
        city="Lahore",
        email="behrozkareem1232@gmail.com",
        password=create_hash_password("Ground1234$!")
    )
    session.add(seller2)
    session.commit()
    session.refresh(seller2)

    product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        seller_id=seller2.id,
        quantity=1
    )

    session.add(product)
    session.commit()
    session.refresh(product)

    product_update = UpdateProduct(
        price=520.0,
        quantity=100
    )

    with pytest.raises(exceptions.SellerProductNotFound):
        update_product_attributes(product.id, product_update, seller_dict, session)

def test_update_product_but_seller_product_status_not_available(session):
    seller1 = Sellers(
        name="Hamdan Khalid",
        age=20,
        phone_number="03190286038",
        city="Karachi",
        email="hamdankhalid663@gmail.com",
        password=create_hash_password("Bismillah2830")
    )
    session.add(seller1)
    session.commit()
    session.refresh(seller1)

    seller_dict = seller1.model_dump()

    product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        seller_id=seller1.id,
        quantity=1,
        status="Not Available"
    )

    session.add(product)
    session.commit()
    session.refresh(product)

    product_update = UpdateProduct(
        price=520.0,
        quantity=100
    )

    with pytest.raises(exceptions.SellerProductNotFound):
        update_product_attributes(product.id, product_update, seller_dict, session)

def test_update_product_successfully(session):
    seller1 = Sellers(
        name="Hamdan Khalid",
        age=20,
        phone_number="03190286038",
        city="Karachi",
        email="hamdankhalid663@gmail.com",
        password=create_hash_password("Bismillah2830")
    )
    session.add(seller1)
    session.commit()
    session.refresh(seller1)

    seller_dict = seller1.model_dump()

    product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        seller_id=seller1.id,
        quantity=1
    )

    session.add(product)
    session.commit()
    session.refresh(product)

    product_update = UpdateProduct(
        price=520.0,
        quantity=100
    )

    update_product_attributes(product.id, product_update, seller_dict, session)
    assert product.price == 520.0
    assert product.quantity == 100


def test_update_product_cache_deleted_successfully(session):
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

    seller_data = {
        "id": 1,
        "email":"hamdankhalid663@gmail.com",
    }

    product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        seller_id=new_seller.id,
        quantity=1
    )

    session.add(product)
    session.commit()
    session.refresh(product)

    product_update = UpdateProduct(
        price=460
    )

    with patch("app.services.product_service.delete_seller_products_in_cache",
        return_value=1) as fake_cache:
            result = update_product_attributes(product.id, product_update, seller_data, session)
            assert product.price == 460
            assert result["Message"] == "Product successfully updated"
            fake_cache.assert_called_once_with(1)


def test_update_product_cache_not_found(session):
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

    seller_data = {
        "id": 1,
        "email":"hamdankhalid663@gmail.com",
    }

    product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        seller_id=new_seller.id,
        quantity=1
    )

    session.add(product)
    session.commit()
    session.refresh(product)

    product_update = UpdateProduct(
        price=460
    )

    with patch("app.services.product_service.delete_seller_products_in_cache",
        return_value=None) as fake_cache:
            result = update_product_attributes(product.id, product_update, seller_data, session)
            assert product.price == 460
            assert result["Message"] == "Product successfully updated"
            fake_cache.assert_called_once_with(1)


def test_deactivate_seller_product_unauthorized_seller(session):
    seller: dict = {
          "id": 1,
          "email": "hamdankhalid663@gmail.com"
     }

    product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        seller_id=seller["id"],
        quantity=1
    )

    with pytest.raises(exceptions.UnauthorizedSeller):
        deactivate_seller_product(product.id, seller, session)

def test_deactivate_seller_product_but_product_not_found(session):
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


    seller: dict = {
          "id": 1,
          "email": "hamdankhalid663@gmail.com"
     }

    product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        seller_id=seller["id"],
        quantity=1
    )

    with pytest.raises(exceptions.ProductNotFound):
        deactivate_seller_product(product.id, seller, session)


def test_deactivate_seller_product_but_seller_not_found(session):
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

    seller: dict = {
          "id": 1,
          "email": "hamdankhalid663@gmail.com"
     }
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

    with pytest.raises(exceptions.SellerProductNotFound):
        deactivate_seller_product(product.id, seller, session)


def test_deactivate_seller_product_but_product_already_deactivate(session):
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

    seller: dict = {
          "id": 1,
          "email": "hamdankhalid663@gmail.com"
     }

    product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        seller_id=seller["id"],
        quantity=1,
        status="Not Available"
    )
    session.add(product)
    session.commit()
    session.refresh(product)

    with pytest.raises(exceptions.ProductAlreadyDeactivate):
        deactivate_seller_product(product.id, seller, session)

def test_deactivate_seller_product_but_database_error(session):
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

    seller: dict = {
          "id": 1,
          "email": "hamdankhalid663@gmail.com"
     }

    product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        seller_id=seller["id"],
        quantity=1
    )
    session.add(product)
    session.commit()
    session.refresh(product)

    with patch("app.services.product_service.find_carts_in_database",
               side_effect=SQLAlchemyError):
        with pytest.raises(exceptions.DatabaseError):
            deactivate_seller_product(product.id, seller, session)

def test_deactivate_seller_product_cache_deleted(session):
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

    seller: dict = {
        "id": 1,
        "email": "hamdankhalid663@gmail.com"
    }

    product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        seller_id=new_seller.id,
        quantity=1
    )
    session.add(product)
    session.commit()
    session.refresh(product)

    with patch("app.services.product_service.delete_seller_products_in_cache") as mock_cache_delete:
        mock_cache_delete.return_value=1

        result = deactivate_seller_product(product.id, seller, session)
        assert result["message"] == "Product successfully deleted."
        mock_cache_delete.assert_called_once_with(seller["id"])

def test_deactivate_seller_product_cache_miss(session):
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

    seller: dict = {
        "id": 1,
        "email": "hamdankhalid663@gmail.com"
    }

    product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        seller_id=new_seller.id,
        quantity=1
    )
    session.add(product)
    session.commit()
    session.refresh(product)

    with patch("app.services.product_service.delete_seller_products_in_cache") as mock_cache_delete:
        mock_cache_delete.return_value=0

        result = deactivate_seller_product(product.id, seller, session)
        assert result["message"] == "Product successfully deleted."
        mock_cache_delete.assert_called_once_with(seller["id"])

def test_find_seller_products_with_unauthorized_seller(session):
    seller1: dict = {
        "id": 1,
        "email": "hamdankhalid663@gmail.com"
    }

    with pytest.raises(exceptions.UnauthorizedSeller):
        find_seller_products(seller1, session)

def test_find_seller_products_with_seller_product_not_found(session):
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
    
    seller1: dict = {
        "id": 1,
        "email": "hamdankhalid663@gmail.com"
    }

    with pytest.raises(exceptions.SellerProductNotFound):
        find_seller_products(seller1, session)


def test_find_seller_products_cache_hit(session):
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

    product = {
        "name":"Hand free",
        "price":500,
        "weight":"0.10gm",
        "colour":"white",
        "brand":"Ronin",
        "description":"This hand free sound is very smooth and soft.",
        "seller_id":new_seller.id,
        "quantity":1
    }
    
    seller1: dict = {
        "id": 1,
        "email": "hamdankhalid663@gmail.com"
    }

    with patch("app.services.product_service.get_seller_products_in_cache",
               return_value=product) as fake_cache, patch(
                   "app.services.product_service.find_seller_products_in_database"
               ) as fake_database, patch(
                   "app.services.product_service.store_seller_products_in_cache"
               ) as fake_store_cache:
        
        result = find_seller_products(seller1, session)
        fake_cache.assert_called_once_with(seller1["id"])
        fake_database.assert_not_called()
        fake_store_cache.assert_not_called()
        assert result == {"products": product}

def test_find_seller_products_cache_miss(session):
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

    seller1: dict = {
        "id": 1,
        "email": "hamdankhalid663@gmail.com"
    }

    product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        seller_id=new_seller.id,
        quantity=1
    )
    session.add(product)
    session.commit()
    session.refresh(product)

    with patch("app.services.product_service.get_seller_products_in_cache",
        return_value=None) as fake_cache , patch(
            "app.services.product_service.find_seller_products_in_database", 
            return_value=[product]
                ) as fake_database, patch(
                   "app.services.product_service.store_seller_products_in_cache") as fake_cache_store:

        data = find_seller_products(seller1, session)

        fake_cache.assert_called_once_with(seller1['id'])
        fake_database.assert_called_once_with(seller1["id"], session)
        fake_cache_store.assert_called_once_with(seller1["id"], [product])

        result = product.model_dump(mode="json")
        assert data == {"products": [result]}

def test_find_seller_product_with_unauthorized_seller(session):
    seller: dict = {
        "id": 1,
        "email": "hamdankhalid663@gmail.com"
    }

    with pytest.raises(exceptions.UnauthorizedSeller):
        find_seller_product(12, seller, session)

def test_find_seller_product_but_seller_product_not_find(session):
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

    seller1: dict = {
        "id": new_seller.id,
        "email": "hamdankhalid663@gmail.com"
    }

    product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        seller_id=4,
        quantity=1
    )
    session.add(product)
    session.commit()
    session.refresh(product)

    with pytest.raises(exceptions.SellerProductNotFound):
        find_seller_product(product.id, seller1, session)

def test_find_seller_product_but_database_error(session):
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

    seller1: dict = {
        "id": new_seller.id,
        "email": "hamdankhalid663@gmail.com"
    }

    product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        seller_id=new_seller.id,
        quantity=1
    )
    session.add(product)
    session.commit()
    session.refresh(product)

    with patch("app.services.product_service.find_seller_product_with_id",
               side_effect=SQLAlchemyError):
        with pytest.raises(exceptions.DatabaseError):
            find_seller_product(product.id, seller1, session)

def test_find_seller_product_successfully(session):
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

    seller1: dict = {
        "id": new_seller.id,
        "email": "hamdankhalid663@gmail.com"
    }

    product = Products(
        name="Hand free",
        price=500,
        weight="0.10gm",
        colour="white",
        brand="Ronin",
        description="This hand free sound is very smooth and soft.",
        seller_id=new_seller.id,
        quantity=1
    )
    session.add(product)
    session.commit()
    session.refresh(product)

    expected_result = find_seller_product(product.id, seller1, session)
    assert expected_result["product"]["name"] == "Hand free"
    assert expected_result["product"]["price"] == 500
    assert expected_result["product"]["weight"] == "0.10gm"
    assert expected_result["product"]["colour"] == "white"
    assert expected_result["product"]["brand"] == "Ronin"
    assert expected_result["product"]["description"] == "This hand free sound is very smooth and soft."
    assert expected_result["product"]["seller_id"] == new_seller.id
    assert expected_result["product"]["quantity"] == 1


def test_search_product_not_found(session):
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

    with pytest.raises(exceptions.ProductNotFound):
        user_search_products("Ball", session)

def test_search_product_database_error(session):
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

    with patch("app.services.product_service.get_products", side_effect=SQLAlchemyError):
        with pytest.raises(exceptions.DatabaseError):
            user_search_products("Ball", session)

def test_search_product_successfully(session):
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

    result = user_search_products("Cream", session)

    product_names = [product["name"] for product in result["products"]]

    assert "Winter Cream" in product_names
    assert "Petroleum Cream" in product_names

def test_create_order_fails_but_user_not_found(session):
    user: dict = {
        "id": 1,
        "email": "hamdan@gmail.com",
        "password": "Bismillah2830"
    } 
    with pytest.raises(exceptions.UserNotFound):
        order = CreateOrder(
            quantity=200
        )

        create_product_order(2, order, user, session)

def test_create_order_fails_when_product_not_found(session):
    new_user = Users(
        name="Hamdan",
        age=21,
        city="Islamabad",
        phone_number="03190286038",
        email="hamdan@gmail.com",
        password="Bismillah2830"
    )
    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    user: dict = {
        "id": 1,
        "email": "hamdan@gmail.com",
    }

    product_order= CreateOrder(
        quantity=20
    )

    with pytest.raises(exceptions.ProductNotFound):
        create_product_order(2, product_order, user, session)

def test_create_order_fails_when_product_is_out_of_stock(session):
    new_user = Users(
        name="Hamdan",
        age=21,
        city="Islamabad",
        phone_number="03190286038",
        email="hamdan@gmail.com",
        password="Bismillah2830"
    )

    product = Products(
        name="Winter Cream",
        price=1900.0,
        colour="White",
        brand="Cerave",
        description="This cream is very good for skin.",
        quantity=0,
        weight="300gm",
        seller_id=8
        )

    session.add_all([new_user, product])
    session.commit()
    session.refresh(new_user)
    session.refresh(product)

    user: dict = {
        "id": new_user.id,
        "email": "hamdan@gmail.com",
    }

    product_order= CreateOrder(
        quantity=20
    )

    with pytest.raises(exceptions.ProductOutOfStock):
        create_product_order(product.id, product_order, user, session)

def test_create_order_fails_when_order_quantity_exceeds_available_stock(session):
    new_user = Users(
        name="Hamdan",
        age=21,
        city="Islamabad",
        phone_number="03190286038",
        email="hamdan@gmail.com",
        password="Bismillah2830"
    )

    product = Products(
        name="Winter Cream",
        price=1900.0,
        colour="White",
        brand="Cerave",
        description="This cream is very good for skin.",
        quantity=100,
        weight="300gm",
        seller_id=8
        )

    session.add_all([new_user, product])
    session.commit()
    session.refresh(new_user)
    session.refresh(product)

    user: dict = {
        "id": 1,
        "email": "hamdan@gmail.com",
    }

    product_order= CreateOrder(
        quantity=101
    )

    with pytest.raises(exceptions.QuantityOrderError):
        create_product_order(product.id, product_order, user, session)

def test_create_order_fails_when_user_quantity_is_invalid(session):
    new_user = Users(
        name="Hamdan",
        age=21,
        city="Islamabad",
        phone_number="03190286038",
        email="hamdan@gmail.com",
        password="Bismillah2830"
    )

    product = Products(
        name="Winter Cream",
        price=1900.0,
        colour="White",
        brand="Cerave",
        description="This cream is very good for skin.",
        quantity=200,
        weight="300gm",
        seller_id=8
        )

    session.add_all([new_user, product])
    session.commit()
    session.refresh(new_user)
    session.refresh(product)

    user: dict = {
        "id": 1,
        "email": "hamdan@gmail.com",
    }

    product_order= CreateOrder(
        quantity=-4
    )

    with pytest.raises(exceptions.InvalidQuantity):
        create_product_order(product.id, product_order, user, session)


def test_create_order_fails_when_user_quantity_is_invalid(session):
    new_user = Users(
        name="Hamdan",
        age=21,
        city="Islamabad",
        phone_number="03190286038",
        email="hamdan@gmail.com",
        password="Bismillah2830"
    )

    product = Products(
        name="Winter Cream",
        price=1900.0,
        colour="White",
        brand="Cerave",
        description="This cream is very good for skin.",
        quantity=200,
        weight="300gm",
        seller_id=8
        )

    session.add_all([new_user, product])
    session.commit()
    session.refresh(new_user)
    session.refresh(product)

    user: dict = {
        "id": 1,
        "email": "hamdan@gmail.com",
    }

    product_order= CreateOrder(
        quantity=-4
    )

    with pytest.raises(exceptions.InvalidQuantity):
        create_product_order(product.id, product_order, user, session)


def test_create_order_successfully(session):
    new_user = Users(
        name="Hamdan",
        age=21,
        city="Islamabad",
        phone_number="03190286038",
        email="hamdan@gmail.com",
        password="Bismillah2830"
    )

    product = Products(
        name="Winter Cream",
        price=1900.0,
        colour="White",
        brand="Cerave",
        description="This cream is very good for skin.",
        quantity=200,
        weight="300gm",
        seller_id=8
        )

    session.add_all([new_user, product])
    session.commit()
    session.refresh(new_user)
    session.refresh(product)

    user: dict = {
        "id": new_user.id,
        "email": new_user.email,
    }

    product_order= CreateOrder(
        quantity=5
    )

    new_order = create_product_order(product.id, product_order, user, session)

    assert new_order["message"] == "your order submited successfully"

from unittest.mock import Mock, patch

def test_create_order_insufficient_stock(session):
    new_user = Users(
        name="Hamdan",
        age=21,
        city="Islamabad",
        phone_number="03190286038",
        email="hamdan@gmail.com",
        password="Bismillah2830"
    )

    product = Products(
        name="Winter Cream",
        price=1900.0,
        colour="White",
        brand="Cerave",
        description="This cream is very good for skin.",
        quantity=200,
        weight="300gm",
        seller_id=8
        )

    session.add_all([new_user, product])
    session.commit()
    session.refresh(new_user)
    session.refresh(product)

    user = {
        "id": 1
    }

    create_order = CreateOrder(
        quantity=2,
        status="Pending"
    )

    fake_result = Mock()
    fake_result.rowcount = 0

    with patch.object(session, "execute", return_value=fake_result):

        with pytest.raises(exceptions.QuantityOrderError) as error:

            create_product_order(
                product_id=1,
                create_order=create_order,
                user=user,
                session=session
            )

    assert str(error.value) == "Insufficient stock!"