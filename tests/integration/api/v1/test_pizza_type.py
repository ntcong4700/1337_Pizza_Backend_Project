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


"""import pytest

import app.api.v1.endpoints.pizza_type.crud as pizza_type_crud
from app.api.v1.endpoints.pizza_type.schemas import PizzaTypeCreateSchema
from app.api.v1.endpoints.pizza_type.schemas import PizzaTypeToppingQuantityCreateSchema
from app.api.v1.endpoints.dough.crud import create_dough
from tests.integration.api.v1.test_topping import generate_random_name
from app.api.v1.endpoints.dough.schemas import DoughCreateSchema
import app.api.v1.endpoints.topping.crud as topping_crud
import app.api.v1.endpoints.topping.schemas as topping_schema

from app.database.connection import SessionLocal
from decimal import Decimal
from app.database.models import PizzaType


@pytest.fixture(scope='module')
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_create_read_update_pizza_type(db):
    # test create
    # arrange
    name = generate_random_name()
    dough_test = {
        'name': name,
        'price': Decimal(5.2),
        'description': 'test',
        'stock': 12,
    }
    dough_test_schema = DoughCreateSchema(**dough_test)
    created_dough = create_dough(dough_test_schema, db)
    pizza_type = {
        'name': generate_random_name(),
        'price': Decimal(1.5),
        'description': 'test',
        'dough_id': created_dough.id,
    }
    number_pizza_type = len(pizza_type_crud.get_all_pizza_types(db))
    pizza_type_schema = PizzaTypeCreateSchema(**pizza_type)
    # act
    created_pizza_type = pizza_type_crud.create_pizza_type(pizza_type_schema, db)
    # assert
    assert number_pizza_type + 1 == len(pizza_type_crud.get_all_pizza_types(db))

    # update test and read
    # arrange
    neu_pizza_type = {
        'name': generate_random_name(),
        'price': Decimal(1.5),
        'description': 'other description',
        'dough_id': created_dough.id,
    }
    # act
    neu_pizza_type_schema = PizzaTypeCreateSchema(**neu_pizza_type)
    neu_pizza_type_entity = pizza_type_crud.update_pizza_type(created_pizza_type, neu_pizza_type_schema, db)
    # assert
    assert neu_pizza_type_entity.description == 'other description'

    # test delete
    # act
    pizza_type_crud.delete_pizza_type_by_id(neu_pizza_type_entity.id, db)
    pizza_type_entity = pizza_type_crud.get_pizza_type_by_name(name, db)
    # assert
    assert pizza_type_entity is None
    assert number_pizza_type == len(pizza_type_crud.get_all_pizza_types(db))


def test_crud_topping_pizza_type(db):
    # test_create_topping_pizza_type
    # arrange
    name = generate_random_name()
    dough_test = {
        'name': name,
        'price': Decimal(5.2),
        'description': 'test',
        'stock': 12,
    }
    dough_test_schema = DoughCreateSchema(**dough_test)
    created_dough = create_dough(dough_test_schema, db)
    pizza_type = {
        'name': generate_random_name(),
        'price': Decimal(1.5),
        'description': 'test',
        'dough_id': created_dough.id,
    }
    pizza_type_schema = PizzaTypeCreateSchema(**pizza_type)
    created_pizza_type = pizza_type_crud.create_pizza_type(pizza_type_schema, db)
    number_of_topping_pizza_type = len(
        pizza_type_crud.get_joined_topping_quantities_by_pizza_type(created_pizza_type.id, db))
    random_name = generate_random_name()
    topping_data = {
        'name': random_name,
        'price': 2.5,
        'description': 'test',
        'stock': 21,
    }
    # act
    topping_instance = topping_schema.ToppingCreateSchema(**topping_data)
    created_topping = topping_crud.create_topping(topping_instance, db)

    pizza_type_topping_example = {
        'name': pizza_type_schema.name,
        'price': pizza_type_schema.price,
        'description': pizza_type_schema.description,
        'quantity': 5,
        'topping_id': created_topping.id,
    }
    topping_for_pizza_type_schema = PizzaTypeToppingQuantityCreateSchema(**pizza_type_topping_example)
    # act
    pizza_type_crud.create_topping_quantity(created_pizza_type, topping_for_pizza_type_schema, db)
    # assert
    assert number_of_topping_pizza_type + 1 == len(
        pizza_type_crud.get_joined_topping_quantities_by_pizza_type(created_pizza_type.id, db))
    # test read
    # act
    topping_quantity_entity = pizza_type_crud.get_topping_quantity_by_id(created_pizza_type.id, created_topping.id, db)
    # assert
    assert topping_quantity_entity is not None


def create_pizza_type(db) -> PizzaType:
    name = generate_random_name()
    dough_test = {
        'name': name,
        'price': Decimal(5.2),
        'description': 'test',
        'stock': 12,
    }
    dough_test_schema = DoughCreateSchema(**dough_test)
    created_dough = create_dough(dough_test_schema, db)
    pizza_type = {
        'name': generate_random_name(),
        'price': Decimal(1.5),
        'description': 'test',
        'dough_id': created_dough.id,
    }
    pizza_type_schema = PizzaTypeCreateSchema(**pizza_type)
    # act
    created_pizza_type = pizza_type_crud.create_pizza_type(pizza_type_schema, db)
    return created_pizza_type"""
