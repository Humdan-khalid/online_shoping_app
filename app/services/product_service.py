from sqlmodel import Session
from app.database_models.product_model import CreateProduct, Products, UpdateProduct
from app.core import exceptions
from app.repository.product_repo import product_save_in_database, find_seller_product_in_database, find_seller_products_in_database, get_products, find_seller_product_with_id, find_product_with_product_id, find_product_in_database, find_carts_in_database, update_product_attributes_in_database, update_stock
from app.repository.seller_repo import get_seller_from_token
from app.repository.user_repo import get_user_by_id
from app.database_models.order_model import Orders, CreateOrder
from app.utils.redis_cache import get_seller_products_in_cache, store_seller_products_in_cache, delete_seller_products_in_cache
from app.core.log_config import logger
from sqlalchemy.exc import SQLAlchemyError


def create_new_product(product: CreateProduct, session: Session, token: dict):
    try:
        seller = get_seller_from_token(token, session)

        if not seller:
            logger.warning(f"Unauthorized seller tried for the login, but system rejected the token.")
            raise exceptions.UnauthorizedSeller("Unauthorized seller token.")

        new_product = Products(
            name=product.name,
            price=product.price,
            weight=product.weight,
            colour=product.colour,
            brand=product.brand,
            description=product.description,
            quantity=product.quantity,
            seller_id=seller.id
        )

        product_save_in_database(new_product, session)
        return new_product

    except SQLAlchemyError as error:
        logger.exception("Database error while created the new product.")
        session.rollback()

        raise exceptions.DatabaseError(
            "Database Error!"
        ) from error

def update_product_attributes(product_id: int,  product_update: UpdateProduct, seller: dict, session: Session):
    try:
        db_seller = get_seller_from_token(seller, session)

        if not db_seller:
            logger.warning(f"Unauthorized seller tried to update the product, but system rejected the token. | seller_id: {seller['id']}.")
            raise exceptions.UnauthorizedSeller("Unauthorized seller tried to update the product, but system rejected the token.")

        db_product = find_product_in_database(product_id, session)

        if not db_product:
            logger.info(f"Seller product not found in the database! | Product_id: {product_id}")
            raise exceptions.ProductNotFound("Product not found in database!")

        seller_product = find_seller_product_in_database(product_id, seller['id'], session)

        if not seller_product:
            logger.warning(f"Seller attempted to update a product that does not belong to them. | Product_id: {product_id} | seller_id: {seller['id']}")
            raise exceptions.SellerProductNotFound("Product not found!")

        if seller_product.status == "Not Available":
            logger.warning("Seller attempted to update a product but product status is Not Available.")
            raise exceptions.SellerProductNotFound("Product not found!")

        product_convert_dict = product_update.model_dump(exclude_none= True)

        for key, value in product_convert_dict.items():
            setattr(seller_product, key, value)

        update_product_attributes_in_database(seller_product, session)

        delete_seller_products_in_cache(db_seller.id)

        return{"Message" : "Product successfully updated"}

    except SQLAlchemyError as error:
        logger.exception("Database Error! While updated of the product.")
        session.rollback()

        raise exceptions.DatabaseError(
            "Database error!"
        ) from error


def deactivate_seller_product(product_id: int, seller: dict, session: Session):
    try:
        db_seller = get_seller_from_token(seller, session)

        if not db_seller:
            logger.warning(f"Unauthorized seller tried to delete the product, but system rejected the fake token. | seller_id: {seller['id']} | product_id: {product_id}")
            raise exceptions.UnauthorizedSeller(f"Unauthorized seller tried to delete the product, but system rejected the fake token. | seller_id: {seller['id']}")

        db_product = find_product_in_database(product_id, session)

        if not db_product:
            logger.warning(f"Seller find the product for deleting product but product not found | product_id: {product_id} | seller_id: {seller['id']}")
            raise exceptions.ProductNotFound("Product not found!")

        db_seller_product = find_seller_product_in_database(product_id, seller['id'], session)

        if not db_seller_product:
            logger.warning(
                f"Seller attempted to delete another seller's product, "
                f"but the system rejected the request | seller_id: {seller['id']} | " 
                f"product_id: {product_id}")
            raise exceptions.SellerProductNotFound("Product not found!") 

        if db_seller_product.status == "Not Available":
            logger.warning(f"Product status already Not Available. Product_id: {product_id} | seller_id: {seller['id']}.")
            raise exceptions.ProductAlreadyDeactivate("Product already deactivated!")                                                                                                                                                                      

        db_cart = find_carts_in_database(product_id, session)
        
        for cart in db_cart:
            session.delete(cart)

        db_seller_product.status = "Not Available"

        delete_seller_products_in_cache(seller['id'])

        session.commit()

        logger.info("Product successfully deleted to the Cart and successfully status change in database.")
        return{"message": "Product successfully deleted."}

    except SQLAlchemyError as error:
        logger.exception("Database Error! While updated of the product.")
        session.rollback()

        raise exceptions.DatabaseError(
            "Database Error!"
        ) from error


def find_seller_products(seller: dict, session: Session):
    try:
        db_seller = get_seller_from_token(seller, session)

        if not db_seller:
            logger.warning(f"Unauthorized seller tried to get the other seller products, but system rejected the fake token. | seller_id: {seller['id']}")
            raise exceptions.UnauthorizedSeller(f"Unauthorized seller tried to delete the product, but system rejected the fake token. | seller_id: {seller['id']}")

        cache_data = get_seller_products_in_cache(seller['id'])

        if cache_data:
            return {"products": cache_data}

        db_products = find_seller_products_in_database(seller["id"], session)

        if not db_products:
            logger.warning(f"Seller did not find the products | Seller: {seller['id']}")
            raise exceptions.SellerProductNotFound("Product not found!")

        store_seller_products_in_cache(seller['id'], db_products)

        return{
            "products": [
                product.model_dump(mode="json")
                for product in db_products
            ]
        }

    except SQLAlchemyError as error:
        logger.exception("Database Error! While seller get the products.")
        session.rollback()

        raise exceptions.DatabaseError(
            "Database Error!"
        ) from error

def user_search_products(search: str, session: Session):
    try:
        products = get_products(search, session)

        if not products:
            logger.warning("Products not found While user searched the products.")
            raise exceptions.ProductNotFound("Products not found!")


        return {"products": [
                            product.model_dump(mode="json") 
                            for product in products
                            ]}

    except SQLAlchemyError as error:
        logger.exception("Database Error! While user search the product.")
        session.rollback()

        raise exceptions.DatabaseError(
            "Database Error!"
        ) from error 

def find_seller_product(product_id:int , seller: dict, session: Session):
    try:
        db_seller = get_seller_from_token(seller, session)

        if not db_seller:
            logger.warning("Unauthorized seller tried to find the product but system rejected the fake token!")
            raise exceptions.UnauthorizedSeller("Unauthorized seller tried to find the product!")

        product = find_seller_product_with_id(product_id, db_seller.id, session)

        if not product:
            logger.warning(f"Seller try to find the product but Product not found | product_id:{product_id}")
            raise exceptions.SellerProductNotFound("Product not found")
        
        product_convert_dict = product.model_dump(mode="json")
        return {"product": product_convert_dict}

    except SQLAlchemyError as error:
        logger.exception("Database Error! While user search the product.")
        session.rollback()

        raise exceptions.DatabaseError(
            "Database Error!"
        ) from error

def create_product_order(product_id: int, create_order: CreateOrder,  user: dict, session: Session):
    try:
        db_user = get_user_by_id(user, session)

        if not db_user:
            logger.warning(f"Unauthorized user tried to create the order with fake token. | user_id: {user['id']}")
            raise exceptions.UserNotFound("User not found")

        db_product = find_product_with_product_id(product_id, session)

        if not db_product:
            logger.info(f"User try to find the product but product not found! product_id: {product_id}")
            raise exceptions.ProductNotFound("Product not found!")

        if create_order.quantity <= 0:
            logger.warning(f"User give the invalid product quantity {create_order.quantity}. | user_id: {user['id']} | product_id: {db_product.id}")
            raise exceptions.InvalidQuantity("Invalid quantity")
        
        if db_product.quantity == 0:
            logger.warning(f"User found the product but product is out of stock! | product_id: {product_id} | user_id: {user['id']}")
            raise exceptions.ProductOutOfStock("Product is Out of stock!")

        if create_order.quantity > db_product.quantity:
            logger.warning(f"Requested quantity exceeds available stock! | product_id: {product_id} | user_id: {user['id']} | quantity: {create_order.quantity} | Available stock: {db_product.quantity}")
            raise exceptions.RequestQuantityExceedsStock("Quantity Error!")
    

        new_stock = update_stock(product_id, create_order)

        result = session.execute(
            new_stock.execution_options(
                synchronize_session=False
            )
        )

        if result.rowcount == 0:
            session.rollback()
            raise exceptions.StockUpdateConfilct(
                "Stock availability changed. Please try again!"
            )

        amount = db_product.price * create_order.quantity

        order = Orders(
            product_id=db_product.id,
            product_name=db_product.name,
            seller_id=db_product.seller_id,
            user_id=db_user.id,
            quantity=create_order.quantity,
            product_price=db_product.price,
            total_amount=amount,
            status=create_order.status
        )

        session.add(order)
        session.commit()
        session.refresh(order)

        logger.info(f"User order successfully  created. | user_id: {user['id']} | product_id: {db_product.id}.")
        return{"message": "your order submited successfully"}

    except SQLAlchemyError as error:
        logger.exception("Database Error! While user create the order.")
        session.rollback()

        raise exceptions.DatabaseError(
            "Database Error!"
        ) from error

    


    