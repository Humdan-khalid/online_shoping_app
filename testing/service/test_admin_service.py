from app.services.admin_service import create_admin_account
from app.database_models.admin_model import Admin, CreateAdmin
from app.core import exceptions
import pytest
from unittest.mock import patch
from sqlalchemy.exc import SQLAlchemyError

def test_create_admin_fails_when_admin_already_exists(session):
    admin1 = Admin(
        name="Muhammad Bilal",
        age=22,
        city="Kolkata",
        phone_number="03190286038",
        email="muhammadbilal@gmail.com",
        password="Bismillah2830!"
    )
    session.add(admin1)
    session.commit()
    session.refresh(admin1)

    with pytest.raises(exceptions.AdminAlreadyExist):
        create_admin_account(admin1, session)

def test_create_admin_fails_when_admin_identity_already_exists(session):
    admin1 = Admin(
        name="Muhammad Bilal",
        age=22,
        city="Kolkata",
        phone_number="03190286038",
        email="muhammadbilal@gmail.com",
        password="Bismillah2830!"
    )
    session.add(admin1)
    session.commit()
    session.refresh(admin1)

    admin2 = CreateAdmin(
        name = "Hamdan Khalid",
        age = 28,
        city="Karachi",
        phone_number="03190286038",
        email="hamdan@gmail.com",
        password="Bismillah2830!"
    )

    with pytest.raises(exceptions.DuplicateAdminData):
        create_admin_account(admin2, session)

def test_create_admin_fails_when_database_error(session):
    new_admin = CreateAdmin(
        name="Zarnab Khan",
        age=32,
        city="Islamabad",
        phone_number="03373625252",
        email="zarnabkhan@gmail.com",
        password="IT2664$!!#%!"
    )
    with patch("app.services.admin_service.get_admin_in_database_by_email",
               side_effect=SQLAlchemyError):
        with pytest.raises(exceptions.DatabaseError):
            create_admin_account(new_admin, session)

def test_create_admin_successfully(session):
    new_admin = CreateAdmin(
        name="Muhammad Bilal",
        age=22,
        city="Kolkata",
        phone_number="03190286038",
        email="muhammadbilal@gmail.com",
        password="Bismillah2830!"
    )

    result = create_admin_account(new_admin, session)

    assert result.name == "Muhammad Bilal"
    assert result.age == 22
    assert result.city == "Kolkata"
    assert result.phone_number == "03190286038"
    assert result.email == "muhammadbilal@gmail.com"
    assert "password" not in result
    
