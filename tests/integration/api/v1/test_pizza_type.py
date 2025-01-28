import pytest

import app.api.v1.endpoints.pizza_type.crud as pt_crud
import app.api.v1.endpoints.dough.crud as dough_crud
import app.api.v1.endpoints.topping.crud as topping_crud
import app.api.v1.endpoints.order.stock_logic.stock_ingredients_crud as stock_ingredients_crud
import app.api.v1.endpoints.sauce.crud as sauce_crud

from app.api.v1.endpoints.pizza_type.schemas import (PizzaTypeCreateSchema as PTCS,
                                                     PizzaTypeToppingQuantityCreateSchema as PTTQCS)
from app.api.v1.endpoints.topping.schemas import ToppingCreateSchema
from app.api.v1.endpoints.dough.schemas import DoughCreateSchema
from app.api.v1.endpoints.sauce.schemas import SauceCreateSchema

from decimal import Decimal

from app.database.connection import SessionLocal


@pytest.fixture(scope='module')
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_pizza_type_crud(db):
    new_pizza_type_name = 'test_pizza_type'
    new_price = Decimal('5.2')
    new_description = 'test_description'

    new_dough_name = 'test_dough'
    new_dough_price = Decimal('5.2')
    new_dough_description = 'test_dough_description'
    new_dough_stock = 0

    db_dough = dough_crud.create_dough(DoughCreateSchema(name=new_dough_name,
                                                         price=new_dough_price,
                                                         description=new_dough_description,
                                                         stock=new_dough_stock), db)

    sauce_name = 'test_sauce'
    db_sauce = sauce_crud.create_sauce(SauceCreateSchema(name=sauce_name), db)

    number_of_pizza_types_before = len(pt_crud.get_all_pizza_types(db))

    # Arrange: Instantiate a new pizza_type object
    pizza_type = PTCS(name=new_pizza_type_name, price=new_price,
                      description=new_description, dough_id=db_dough.id, sauce_id=db_sauce.id)

    # Act: Add pizza_type to database
    db_pizza_type = pt_crud.create_pizza_type(pizza_type, db)
    created_pizza_type_id = db_pizza_type.id

    # Assert: One more pizza_type in database
    pizza_types = pt_crud.get_all_pizza_types(db)
    assert len(pizza_types) == number_of_pizza_types_before + 1

    # Act: Re-read pizza_type from database
    read_pizza_type = pt_crud.get_pizza_type_by_id(created_pizza_type_id, db)
    read_pizza_type_name = pt_crud.get_pizza_type_by_name(new_pizza_type_name, db)

    # Assert: Correct pizza_type was stored in database
    joined_topping_quantity = pt_crud.get_joined_topping_quantities_by_pizza_type(created_pizza_type_id, db)
    assert len(joined_topping_quantity) == 0
    assert read_pizza_type.id == created_pizza_type_id
    assert read_pizza_type.name == new_pizza_type_name
    assert read_pizza_type.price == new_price
    assert read_pizza_type.description == new_description
    assert read_pizza_type_name.name == new_pizza_type_name
    assert stock_ingredients_crud.ingredients_are_available(read_pizza_type) is False

    # Arrange: Instantiate a new topping_quantity object
    new_topping_name = 'test_topping'
    new_topping_price = Decimal('5.2')
    new_topping_description = 'test_description'
    new_topping_stock = 0
    db_topping = topping_crud.create_topping(ToppingCreateSchema(name=new_topping_name,
                                                                 price=new_topping_price,
                                                                 description=new_topping_description,
                                                                 stock=new_topping_stock), db)
    pizza_type_topping_quantity = 2
    stock_ingredients_crud.increase_stock_of_ingredients(read_pizza_type, db)

    # Act: Add topping_quantity to database
    pt_crud.create_topping_quantity(read_pizza_type,
                                    PTTQCS(quantity=pizza_type_topping_quantity,
                                           topping_id=db_topping.id),
                                    db)

    # Assert: Correct topping_quantity was stored in database
    read_topping_quantity = pt_crud.get_topping_quantity_by_id(created_pizza_type_id,
                                                               db_topping.id,
                                                               db)
    assert read_topping_quantity.pizza_type_id == created_pizza_type_id
    assert read_topping_quantity.topping_id == db_topping.id
    assert read_topping_quantity.quantity == pizza_type_topping_quantity
    assert stock_ingredients_crud.ingredients_are_available(read_pizza_type) is False

    # Arrange: Get stock of ingredients
    dough_stock_before = read_pizza_type.dough.stock

    # Act: Increase stock of ingredients
    stock_ingredients_crud.increase_stock_of_ingredients(read_pizza_type, db)

    # Assert: Correct stock was stored in database
    assert read_pizza_type.dough.stock == dough_stock_before + 1
    assert stock_ingredients_crud.ingredients_are_available(read_pizza_type) is True

    # Act: Reduce stock of ingredients
    stock_ingredients_crud.reduce_stock_of_ingredients(read_pizza_type, db)

    # Assert: Correct stock was stored in database
    assert read_pizza_type.dough.stock == dough_stock_before

    # Act: Delete topping_quantity
    pt_crud.delete_topping_quantity_by_id(created_pizza_type_id, db_topping.id, db)

    # Assert: Topping_quantity deleted successfully
    deleted_topping_quantity = pt_crud.get_topping_quantity_by_id(created_pizza_type_id,
                                                                  db_topping.id,
                                                                  db)
    assert deleted_topping_quantity is None

    # Arrange: Data for update pizza_type
    update_pizza_type_name = 'test_update_pizza_type'
    update_price = Decimal('9.2')
    update_description = 'test_update_description'

    update_dough_name = 'test_update_dough'
    update_dough_price = Decimal('9.2')
    update_dough_description = 'test_update_dough_description'
    update_stock = 20

    db_update_dough = dough_crud.create_dough(DoughCreateSchema(name=update_dough_name,
                                                                price=update_dough_price,
                                                                description=update_dough_description,
                                                                stock=update_stock), db)

    # Act: Update pizza_type
    pt_crud.update_pizza_type(read_pizza_type,
                              PTCS(name=update_pizza_type_name,
                                   price=update_price,
                                   description=update_description,
                                   dough_id=db_update_dough.id,
                                   sauce_id=db_sauce.id),
                              db)

    # Assert: Pizza_type updated successfully
    assert read_pizza_type.name == update_pizza_type_name
    assert read_pizza_type.price == update_price
    assert read_pizza_type.description == update_description
    assert read_pizza_type.dough_id == db_update_dough.id

    # Act: Delete pizza_type
    pt_crud.delete_pizza_type_by_id(created_pizza_type_id, db)

    # Assert: Correct pizza_type was deleted from database
    deleted_pizza_type = pt_crud.get_pizza_type_by_id(created_pizza_type_id, db)
    pizza_types = pt_crud.get_all_pizza_types(db)
    assert len(pizza_types) == number_of_pizza_types_before
    assert deleted_pizza_type is None

    topping_crud.delete_topping_by_id(db_topping.id, db)
    dough_crud.delete_dough_by_id(db_dough.id, db)
    dough_crud.delete_dough_by_id(db_update_dough.id, db)
    sauce_crud.delete_sauce_by_id(db_sauce.id, db)
