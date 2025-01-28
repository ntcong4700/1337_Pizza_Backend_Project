import app.api.v1.endpoints.sauce.crud as sauce_crud
from app.api.v1.endpoints.sauce.schemas import SauceCreateSchema

import pytest

from decimal import Decimal

from app.database.connection import SessionLocal


@pytest.fixture(scope='module')
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_sauce_crud(db):
    name = 'test_sauce'
    price = Decimal('1.5')
    description = 'Test description'
    stock = 5
    number_of_sauces_before = len(sauce_crud.get_all_sauces(db))

    # Arrange: Instantiate a new sauce object
    sauce = SauceCreateSchema(name=name, price=price,
                              description=description, stock=stock)

    # Act: Add sauce to database
    db_sauce = sauce_crud.create_sauce(sauce, db)
    created_sauce_id = db_sauce.id

    # Act: Re-read sauce from database
    read_sauce = sauce_crud.get_sauce_by_id(created_sauce_id, db)
    read_sauce_by_name = sauce_crud.get_sauce_by_name(name, db)

    # Assert: Correct sauce was stored in database
    assert read_sauce.id == created_sauce_id
    assert read_sauce.name == name
    assert read_sauce.price == price
    assert read_sauce.description == description
    assert read_sauce.stock == stock
    assert read_sauce_by_name.name == name

    # Arrange: Data for update sauce
    update_name = 'test_update_sauce'
    update_price = Decimal('9.2')
    update_description = 'test_update_sauce_description'
    update_stock = 20

    # Act: Update sauce
    sauce_crud.update_sauce(read_sauce,
                            SauceCreateSchema(name=update_name,
                                              price=update_price,
                                              description=update_description,
                                              stock=update_stock),
                            db)

    # Assert: Sauce updated successfully
    assert read_sauce.name == update_name
    assert read_sauce.price == update_price
    assert read_sauce.description == update_description
    assert read_sauce.stock == update_stock

    # Act: Delete sauce
    sauce_crud.delete_sauce_by_id(created_sauce_id, db)

    # Assert: Correct number of users in database after deletion
    sauces = sauce_crud.get_all_sauces(db)
    assert len(sauces) == number_of_sauces_before

    # Assert: Correct sauce was deleted from database
    deleted_sauce = sauce_crud.get_sauce_by_id(created_sauce_id, db)
    assert deleted_sauce is None
