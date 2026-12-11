from app.repository.admin_repo import get_admin_in_database_by_email
from app.database_models.admin_model import Admin

def test_find_admin_successfully(session):
    admin1 = Admin(
        name="Muhammad Bilal",
        age=22,
        city="Kolkata",
        phone_number="03190286038",
        email="muhammadbilal@gmail.com",
        password="Bismillah2830!"
    )

    admin2 = Admin(
        name="Zarnab Khan",
        age=32,
        city="Islamabad",
        phone_number="03373625252",
        email="zarnabkhan@gmail.com",
        password="IT2664$!!#"
    )

    admin3 = Admin(
        name="Alia Sohail",
        age=19,
        city="Karachi",
        phone_number="0322728844",
        email="alia111@gmail.com",
        password="IT2664$!!#"
    )

    session.add_all([admin1, admin2, admin3])
    session.commit()
    session.refresh(admin1)
    session.refresh(admin2)
    session.refresh(admin3)

    result = get_admin_in_database_by_email(admin2.email, session)

    assert result.name == "Zarnab Khan"
    assert result.age == 32
    assert result.city == "Islamabad"
    assert result.phone_number == "03373625252"
    assert result.email == "zarnabkhan@gmail.com"
    assert result.password == "IT2664$!!#"
    assert result is not None


def test_not_find_admin(session):
    result = get_admin_in_database_by_email("hamdan@gmail.com", session)

    assert result is None