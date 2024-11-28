import app.api.v1.endpoints.topping.crud as topping_crud
from app.api.v1.endpoints.topping.schemas import ToppingCreateSchema

from decimal import Decimal as Dc

from app.database.connection import SessionLocal

import pytest


@pytest.fixture(scope='module')
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_topping_crd(db):   # noqa: F811
    new_topping_name = 'test_topping'
    new_price = Dc('5.2')
    new_description = 'test_description'
    new_stock = 10
    number_of_toppings_before = len(topping_crud.get_all_toppings(db))

    # Arrange: Instantiate a new topping object
    topping = ToppingCreateSchema(name=new_topping_name, price=new_price,
                                  description=new_description, stock=new_stock)

    # Act: Add topping to database
    db_topping = topping_crud.create_topping(topping, db)
    created_topping_id = db_topping.id

    # Assert: One more user in database
    toppings = topping_crud.get_all_toppings(db)
    assert len(toppings) == number_of_toppings_before + 1

    # Act: Re-read user from database
    read_topping = topping_crud.get_topping_by_id(created_topping_id, db)

    # Assert: Correct user was stored in database
    assert read_topping.id == created_topping_id
    assert read_topping.name == new_topping_name
    assert read_topping.price == Dc('5.2')
    assert read_topping.description == new_description
    assert read_topping.stock == new_stock

    # Act: Delete topping
    topping_crud.delete_topping_by_id(created_topping_id, db)

    # Assert: Correct number of toppings in database after deletion
    toppings = topping_crud.get_all_toppings(db)
    assert len(toppings) == number_of_toppings_before

    # Assert: Correct user was deleted from database
    deleted_topping = topping_crud.get_topping_by_id(created_topping_id, db)
    assert deleted_topping is None
