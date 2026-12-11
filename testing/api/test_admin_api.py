from app.database_models.admin_model import CreateAdmin
from unittest.mock import patch
from app.core import exceptions

def test_create_admin_api_fails_when_admin_already_exists(client, admin):
    admin = CreateAdmin(
        name = "Hamdan Khalid",
        age = 28,
        city="Karachi",
        phone_number="03190286038",
        email="hamdankhalid@gmail.com",
        password="Bismillah2830!"
    )

    result = client.post("/create-admin",
                         json=admin.model_dump(mode="json")
                         )
    message= result.json()

    assert result.status_code == 409
    assert message["detail"] == "Admin Account already exist at your email!"


def test_create_admin_api_fails_when_duplicate_admin_data(client, admin):
    admin = CreateAdmin(
        name = "Hamdan Khalid",
        age = 28,
        city="Karachi",
        phone_number="03190286038",
        email="hamdan@gmail.com",
        password="Bismillah2830!"
    )

    result = client.post("/create-admin",
                         json=admin.model_dump(mode="json")
                         )
    message= result.json()

    assert result.status_code == 409
    assert message["detail"] == "Phone number or email already exists!"

def test_create_admin_fails_when_database_error(client):
    admin = CreateAdmin(
        name = "Hamdan Khalid",
        age = 28,
        city="Karachi",
        phone_number="03190286038",
        email="hamdan@gmail.com",
        password="Bismillah2830!"
    )

    with patch("app.api.admin_api.create_admin_account",
               side_effect=exceptions.DatabaseError):
        result = client.post("/create-admin",
                         json=admin.model_dump(mode="json")
                         )
        message = result.json()

    assert result.status_code == 500
    assert message["detail"] == "Internal Server error!"

def test_create_admin_successfully(client):
    admin = CreateAdmin(
        name = "Hamdan Khalid",
        age = 28,
        city="Karachi",
        phone_number="03190286038",
        email="hamdan@gmail.com",
        password="Bismillah2830!"
    )

    result = client.post("/create-admin",
                json=admin.model_dump(mode="json")
                         )
    
    message = result.json()

    assert result.status_code == 201
    assert message["name"] == "Hamdan Khalid"
    assert message["age"] == 28
    assert message["city"] == "Karachi"
    assert message["phone_number"] == "03190286038"
    assert message["email"] == "hamdan@gmail.com"
    assert "id" not in message
    assert "password" not in message