import app.api.v1.endpoints.beverage.crud as beverage_crud
from app.api.v1.endpoints.beverage.schemas import BeverageCreateSchema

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


def test_beverage_crd(db):
    new_beverage_name = 'test_beverage'
    new_price = Decimal('5.2')
    new_description = 'test_description'
    new_stock = 10
    number_of_beverages_before = len(beverage_crud.get_all_beverages(db))

    # Arrange: Instantiate a new beverage object
    beverage = BeverageCreateSchema(name=new_beverage_name, description=new_description,
                                    price=new_price, stock=new_stock)

    # Act: Add beverage to database
    db_beverage = beverage_crud.create_beverage(beverage, db)
    created_beverage_id = db_beverage.id

    # Assert: One more beverage in database
    beverages = beverage_crud.get_all_beverages(db)
    assert len(beverages) == number_of_beverages_before + 1

    # Act: Re-read beverage from database
    read_beverage = beverage_crud.get_beverage_by_id(created_beverage_id, db)

    # Assert: Correct beverage was stored in database
    assert read_beverage.id == created_beverage_id
    assert read_beverage.name == new_beverage_name
    assert read_beverage.description == new_description
    assert read_beverage.price == new_price
    assert read_beverage.stock == new_stock

    # Act: Delete beverage
    beverage_crud.delete_beverage_by_id(created_beverage_id, db)

    # Assert: Correct number of beverage in database after deletion
    beverages = beverage_crud.get_all_beverages(db)
    assert len(beverages) == number_of_beverages_before

    # Assert: Correct beverage was deleted from database
    deleted_beverage = beverage_crud.get_beverage_by_id(created_beverage_id, db)
    assert deleted_beverage is None


"""import pytest
import app.api.v1.endpoints.beverage.crud as beverage_crud
from app.api.v1.endpoints.beverage.schemas import BeverageCreateSchema
from app.database.connection import SessionLocal
from tests.integration.api.v1.test_pizza_type import generate_random_name
from decimal import Decimal
from app.database.models import Beverage


@pytest.fixture(scope='module')
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_crud_beverage(db):
    # test create
    # arrange
    beverage_name = generate_random_name()
    number_of_beverage = len(beverage_crud.get_all_beverages(db))
    beverage_entity_map = {
        'name': beverage_name,
        'price': Decimal(4.1),
        'description': 'test',
        'stock': 8,
    }
    schema_beverage = BeverageCreateSchema(**beverage_entity_map)
    # act
    entity_beverage = beverage_crud.create_beverage(schema_beverage, db)
    # assert
    assert number_of_beverage + 1 == len(beverage_crud.get_all_beverages(db))
    # test read and update
    # arrange
    schema_beverage.name = 'other beverage'
    new_schema_beverage = schema_beverage
    # act
    beverage_crud.update_beverage(entity_beverage, new_schema_beverage, db)
    # assert
    assert beverage_crud.get_beverage_by_name('other beverage', db) is not None
    # test delete
    # act
    beverage_crud.delete_beverage_by_id(entity_beverage.id, db)
    # assert
    assert number_of_beverage == len(beverage_crud.get_all_beverages(db))


def create_beverage(db) -> Beverage:
    beverage_name = generate_random_name()
    beverage_entity_map = {
        'name': beverage_name,
        'price': Decimal(4.1),
        'description': 'test',
        'stock': 8,
    }
    schema_beverage = BeverageCreateSchema(**beverage_entity_map)
    # act
    entity_beverage = beverage_crud.create_beverage(schema_beverage, db)
    return entity_beverage"""
