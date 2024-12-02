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


def test_topping_crud(db):   # noqa: F811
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
    read_topping_name = topping_crud.get_topping_by_name(new_topping_name, db)

    # Assert: Correct user was stored in database
    assert read_topping.id == created_topping_id
    assert read_topping.name == new_topping_name
    assert read_topping.price == new_price
    assert read_topping.description == new_description
    assert read_topping.stock == new_stock
    assert read_topping_name.name == new_topping_name

    # Arrange: Data for update topping
    update_name = 'test_update_topping'
    update_price = Dc('9.2')
    update_description = 'test_update_description'
    update_stock = 20
    update_topping = ToppingCreateSchema(name=update_name, price=update_price,
                                         description=update_description, stock=update_stock)

    # Act: Update topping
    topping_crud.update_topping(read_topping, update_topping, db)
    read_topping = topping_crud.get_topping_by_id(created_topping_id, db)

    # Assert: Topping updated successfully
    assert read_topping.name == update_name
    assert read_topping.price == update_price
    assert read_topping.description == update_description
    assert read_topping.stock == update_stock

    # Act: Delete topping
    topping_crud.delete_topping_by_id(created_topping_id, db)

    # Assert: Correct number of toppings in database after deletion
    toppings = topping_crud.get_all_toppings(db)
    assert len(toppings) == number_of_toppings_before

    # Assert: Correct user was deleted from database
    deleted_topping = topping_crud.get_topping_by_id(created_topping_id, db)
    assert deleted_topping is None
