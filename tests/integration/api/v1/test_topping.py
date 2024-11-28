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


"""import pytest
import random
import string
import app.api.v1.endpoints.topping.crud as topping_crud
import app.api.v1.endpoints.topping.schemas as topping_schema
from app.database.connection import SessionLocal


@pytest.fixture(scope='module')
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def generate_random_name():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=8))

def test_create_read_update_delete_topping(db):
    #--------------------------------------CREATE------------------------------------------#
    # Arrange
    random_name = generate_random_name()
    topping_data = {
        'name': random_name,
        'price': 2.5,
        'description': 'test_description',
        'stock': 10,
    }
    number_of_toppings_before = len(topping_crud.get_all_toppings(db))

    # Act add toping to database
    topping_instance = topping_schema.ToppingCreateSchema(**topping_data)
    created_topping = topping_crud.create_topping(topping_instance, db)

    # Assert test create
    assert number_of_toppings_before + 1 == len(topping_crud.get_all_toppings(db))

    #-------------------------------UPDATE AND READ-----------------------------------------#
    topping_updated = {
        'name': random_name,
        'price': 2.5,
        'description': 'test_description',
        'stock': 11,                       # update stock
    }
    # Act
    new_topping_schema = topping_schema.ToppingCreateSchema(**topping_updated)
    topping_crud.update_topping(created_topping, new_topping_schema, db)

    # Assert
    assert created_topping.id is not None
    assert created_topping.name == random_name
    assert created_topping.price == 2.5
    assert created_topping.description == 'test_description'
    assert created_topping.stock == 11

    #-------------------------------DELETE_TEST----------------------------------------------#
    # Arrange
    topping_crud.delete_topping_by_id(created_topping.id, db)
    # Act
    topping_crud.get_topping_by_name('not existed name', db)
    # Assert
    assert number_of_toppings_before == len(topping_crud.get_all_toppings(db))
"""