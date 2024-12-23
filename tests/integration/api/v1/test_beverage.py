import app.api.v1.endpoints.beverage.crud as beverage_crud
from app.api.v1.endpoints.beverage.schemas import BeverageCreateSchema

import app.api.v1.endpoints.order.stock_logic.stock_beverage_crud as stock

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


def test_beverage_crud(db):
    new_beverage_name = 'test_beverage'
    new_price = Decimal('5.2')
    new_description = 'test_description'
    new_stock = 10

    number_of_beverages_before = len(beverage_crud.get_all_beverages(db))

    test_stock_amount = 15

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
    read_beverage_name = beverage_crud.get_beverage_by_name(new_beverage_name, db)

    # Assert: Correct beverage was stored in database
    assert read_beverage.id == created_beverage_id
    assert read_beverage.name == new_beverage_name
    assert read_beverage.description == new_description
    assert read_beverage.price == new_price
    assert read_beverage.stock == new_stock
    assert read_beverage_name.name == new_beverage_name

    # Act: Data for update beverage
    update_name = 'test_update_beverage'
    update_price = Decimal('9.2')
    update_description = 'test_update_description'
    update_stock = 20
    update_beverage = BeverageCreateSchema(name=update_name, description=update_description,
                                           price=update_price, stock=update_stock)

    # Act: Update beverage
    beverage_crud.update_beverage(read_beverage, update_beverage, db)

    # Assert: Beverage updated successfully
    assert read_beverage.name == update_name
    assert read_beverage.description == update_description
    assert read_beverage.price == update_price
    assert read_beverage.stock == update_stock
    assert stock.beverage_is_available(created_beverage_id, test_stock_amount, db) is True

    # Act: Change beverage_stock
    change_stock_succeed = stock.change_stock_of_beverage(created_beverage_id, -1, db)
    change_stock_failed = stock.change_stock_of_beverage(created_beverage_id, -(db_beverage.stock + 1), db)

    # Assert: Stock changed successfully
    assert change_stock_succeed is True
    assert change_stock_failed is False

    # Act: Delete beverage
    beverage_crud.delete_beverage_by_id(created_beverage_id, db)

    # Assert: Correct number of beverage in database after deletion
    beverages = beverage_crud.get_all_beverages(db)
    assert len(beverages) == number_of_beverages_before

    # Assert: Correct beverage was deleted from database
    deleted_beverage = beverage_crud.get_beverage_by_id(created_beverage_id, db)
    assert deleted_beverage is None
    assert stock.beverage_is_available(created_beverage_id, test_stock_amount, db) is False
    assert stock.change_stock_of_beverage(created_beverage_id, -1, db) is False
