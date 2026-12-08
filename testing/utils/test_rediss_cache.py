from app.utils.redis_cache import get_seller_products_in_cache, delete_seller_products_in_cache, store_seller_products_in_cache
from unittest.mock import patch, MagicMock
import json

def test_get_seller_products_in_cache_miss():
    with patch(
        "app.utils.redis_cache.r.get"
    ) as mock_get:
        mock_get.return_value = None

        result = get_seller_products_in_cache(10)

        assert result is None
        mock_get.assert_called_once_with("seller:10") 


def test_get_seller_products_in_cache():
    new_product = {
        "name": "Ball",
        "price": 200,
        "colour": "white"
    }
    with patch(
        "app.utils.redis_cache.r.get"
    ) as mock_get:
        mock_get.return_value = json.dumps(new_product)

        result = get_seller_products_in_cache(10)

        assert result["name"] == "Ball"
        mock_get.assert_called_once_with("seller:10")

def test_delete_seller_products_in_cache():
    with patch(
        "app.utils.redis_cache.r.delete"
    ) as mock_delete:
        mock_delete.return_value=(1)
        result = delete_seller_products_in_cache(2)

        assert result == 1
        mock_delete.assert_called_once_with("seller:2")

def test_delete_seller_products_cache_miss():
    with patch(
        "app.utils.redis_cache.r.delete"
    ) as mock_delete:
        mock_delete.return_value=(0)
        result = delete_seller_products_in_cache(2)

        assert result == 0
        mock_delete.assert_called_once_with("seller:2")

def test_store_seller_products_in_cache(monkeypatch):
    mock_redis = MagicMock()

    monkeypatch.setattr(
        "app.utils.redis_cache.r",
        mock_redis
    )

    store_seller_products_in_cache(seller_id=1,
                                            seller_products=[]
                                            )

    mock_redis.set.assert_called_once_with(
        "seller:1",
        "[]"
    )

