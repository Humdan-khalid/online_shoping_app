from app.services.product_service import create_new_product, update_product_attributes, deactivate_seller_product, find_seller_products, user_search_products, find_seller_product, create_product_order
from sqlmodel import Session
from fastapi import APIRouter, status, Depends, HTTPException
from app.database_models.product_model import CreateProduct, ReadProducts, UpdateProduct, ReadProduct
from app.database_config.database_connection import get_session
from app.core.jwt_token import get_user_token
from app.core import exceptions
from app.database_models.order_model import CreateOrder

router = APIRouter()

@router.post("/product", status_code=status.HTTP_201_CREATED, response_model=ReadProduct)
def new_product(product: CreateProduct, session: Session=Depends(get_session), token: dict=Depends(get_user_token)):
        return create_new_product(product, session, token)

@router.patch("/product/{product_id}", status_code=status.HTTP_200_OK)
def update_product(product_id: int, product: UpdateProduct, seller: dict=Depends(get_user_token), session: Session=Depends(get_session)):
        return update_product_attributes(product_id, product, seller, session)

@router.delete("/product/{product_id}", status_code=status.HTTP_200_OK)
def product_delete(product_id: int, seller: dict=Depends(get_user_token), session: Session=Depends(get_session)):
    try:
        return deactivate_seller_product(product_id, seller, session)
    
    except exceptions.ProductAlreadyDeactivate:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product already deleted!")
    
@router.get("/seller-products", status_code=status.HTTP_200_OK)
def get_products(seller: dict = Depends(get_user_token), session: Session=Depends(get_session)):
    return find_seller_products(seller, session)

@router.get("/search-product", status_code=status.HTTP_200_OK, response_model=ReadProducts)
def search_product(search: str, session: Session=Depends(get_session)):
    return user_search_products(search, session)

@router.get("/seller-product/{product_id}", status_code=status.HTTP_200_OK)
def get_seller_product(product_id: int, seller: dict = Depends(get_user_token), session: Session = Depends(get_session)):
    return find_seller_product(product_id, seller, session)

@router.post("/buy-now/{product_id}", status_code=status.HTTP_201_CREATED)
def buy_now(product_id: int, create_order: CreateOrder, user: dict=Depends(get_user_token), session: Session=Depends(get_session)):
    try:
        return create_product_order(product_id, create_order, user['id'], session)
    except exceptions.UserNotFound:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized User!")
    
    except exceptions.ProductOutOfStock:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product is out of stock!")
    
    except exceptions.RequestQuantityExceedsStock:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Requested quantity exceeds available stock!")
    
    except exceptions.StockUpdateConfilct:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Stock availability changed. Please try again!")

    except exceptions.InvalidQuantity:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Invalid Quantity!")
