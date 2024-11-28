import app.api.v1.endpoints.pizza_type.crud as pizza_type_crud
from app.api.v1.endpoints.pizza_type.schemas import PizzaTypeCreateSchema

import pytest

import app.api.v1.endpoints.dough.crud as dough_crud
from app.api.v1.endpoints.dough.schemas import DoughCreateSchema

from decimal import Decimal

from app.database.connection import SessionLocal


@pytest.fixture(scope='module')
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_pizza_type_crd(db):
    new_pizza_type_name = 'test_pizza_type'
    new_price = Decimal('5.2')
    new_description = 'test_description'

    new_dough_name = 'test_dough'
    new_dough_price = Decimal('5.2')
    new_dough_description = 'test_dough_description'
    new_stock = 10

    dough = DoughCreateSchema(name=new_dough_name, price=new_dough_price,
                              description=new_dough_description,
                              stock=new_stock)
    db_dough = dough_crud.create_dough(dough, db)
    new_dough_id = db_dough.id

    number_of_pizza_types_before = len(pizza_type_crud.get_all_pizza_types(db))

    # Arrange: Instantiate a new pizza_type object
    pizza_type = PizzaTypeCreateSchema(name=new_pizza_type_name, price=new_price,
                                       description=new_description, dough_id=new_dough_id)

    # Act: Add pizza_type to database
    db_pizza_type = pizza_type_crud.create_pizza_type(pizza_type, db)
    created_pizza_type_id = db_pizza_type.id

    # Assert: One more pizza_type in database
    pizza_types = pizza_type_crud.get_all_pizza_types(db)
    assert len(pizza_types) == number_of_pizza_types_before + 1

    # Act: Re-read pizza_type from database
    read_pizza_type = pizza_type_crud.get_pizza_type_by_id(created_pizza_type_id, db)

    # Assert: Correct pizza_type was stored in database
    assert read_pizza_type.id == created_pizza_type_id
    assert read_pizza_type.name == new_pizza_type_name
    assert read_pizza_type.price == new_price
    assert read_pizza_type.description == new_description
    assert read_pizza_type.dough_id == new_dough_id

    # Act: Delete pizza_type
    pizza_type_crud.delete_pizza_type_by_id(created_pizza_type_id, db)

    # Act: Delete Dough
    dough_crud.delete_dough_by_id(new_dough_id, db)

    # Assert: Dough deleted from database
    deleted_dough = dough_crud.get_dough_by_id(new_dough_id, db)
    assert deleted_dough is None

    # Assert: Correct number of pizza_types in database after deletion
    pizza_types = pizza_type_crud.get_all_pizza_types(db)
    assert len(pizza_types) == number_of_pizza_types_before

    # Assert: Correct pizza_type was deleted from database
    deleted_pizza_type = pizza_type_crud.get_pizza_type_by_id(created_pizza_type_id, db)
    assert deleted_pizza_type is None
