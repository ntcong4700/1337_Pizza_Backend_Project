import pytest

import app.api.v1.endpoints.order.crud as order_crud
import app.api.v1.endpoints.user.crud as user_crud
import app.api.v1.endpoints.order.address.crud as address_crud
import app.api.v1.endpoints.pizza_type.crud as pt_crud
import app.api.v1.endpoints.dough.crud as dough_crud
import app.api.v1.endpoints.beverage.crud as beverage_crud
import app.api.v1.endpoints.sauce.crud as sauce_crud

from app.api.v1.endpoints.order.schemas import OrderCreateSchema, OrderStatus, OrderBeverageQuantityCreateSchema
from app.api.v1.endpoints.user.schemas import UserCreateSchema
from app.api.v1.endpoints.order.address.schemas import AddressCreateSchema
from app.api.v1.endpoints.pizza_type.schemas import PizzaTypeCreateSchema as PTCS
from app.api.v1.endpoints.dough.schemas import DoughCreateSchema
from app.api.v1.endpoints.beverage.schemas import BeverageCreateSchema
from app.api.v1.endpoints.sauce.schemas import SauceCreateSchema

from app.database.connection import SessionLocal

from decimal import Decimal


@pytest.fixture(scope='module')
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_order_crud(db):
    number_of_orders_before = len(order_crud.get_all_orders(db))

    # Arrange: create user
    new_user_name = 'test_user'
    new_user = UserCreateSchema(username=new_user_name)
    db_user = user_crud.create_user(new_user, db)
    created_user_id = db_user.id

    # Arrange: create address
    new_street = 'test_street'
    new_post_code = 'test_postcode'
    new_house_number = 39
    new_country = 'test_country'
    new_town = 'test_town'
    new_first_name = 'test_first_name'
    new_last_name = 'test_last_name'
    new_address = AddressCreateSchema(street=new_street, post_code=new_post_code,
                                      house_number=new_house_number, country=new_country,
                                      town=new_town, first_name=new_first_name,
                                      last_name=new_last_name)
    db_address = address_crud.create_address(new_address, db)
    created_address_id = db_address.id

    # Arrange: Instantiate a new order object
    order = OrderCreateSchema(address=new_address, user_id=db_user.id)

    # Act: Add order to database
    db_order = order_crud.create_order(order, db)
    created_order_id = db_order.id

    # Assert: One more order in database
    orders = order_crud.get_all_orders(db)
    assert len(orders) == number_of_orders_before + 1

    # Act: Re-read order from database
    read_order = order_crud.get_order_by_id(created_order_id, db)
    joined_beverage_quantities = order_crud.get_joined_beverage_quantities_by_order(created_order_id, db)

    # Assert: Correct order was stored in database
    assert read_order.id == created_order_id
    assert read_order.order_status == OrderStatus.TRANSMITTED.value
    assert len(joined_beverage_quantities) == 0

    # Arrange: New status
    update_status = OrderStatus.COMPLETED.value

    # Act: Update order_status
    order_crud.update_order_status(read_order, update_status, db)

    # Assert: Order_status updated successfully
    assert read_order.order_status == update_status

    # Act: Get orders by status
    updated_status_orders = order_crud.get_orders_by_status(OrderStatus(update_status), db)

    # Assert: Correct Orders-list
    assert len(updated_status_orders) == 1

    # Arrange: Create new pizza_type
    new_dough_name = 'test_dough'
    new_dough_price = Decimal('5.2')
    new_dough_description = 'test_dough_description'
    new_stock = 1

    db_dough = dough_crud.create_dough(DoughCreateSchema(name=new_dough_name,
                                                         price=new_dough_price,
                                                         description=new_dough_description,
                                                         stock=new_stock), db)

    sauce_name = 'test_sauce'
    db_sauce = sauce_crud.create_sauce(SauceCreateSchema(name=sauce_name), db)

    new_pizza_type_name = 'test_pizza_type'
    new_pizza_price = Decimal('9.2')
    new_description = 'test_description'

    pizza_type = PTCS(name=new_pizza_type_name, price=new_pizza_price,
                      description=new_description, dough_id=db_dough.id, sauce_id=db_sauce.id)

    db_pizza_type = pt_crud.create_pizza_type(pizza_type, db)

    pizzas_of_order_before = len(order_crud.get_all_pizzas_of_order(read_order, db))

    # Act: Add pizza to order
    pizza = order_crud.add_pizza_to_order(read_order, db_pizza_type, db)

    # Assert: Correct pizza was stored in database
    read_pizza = order_crud.get_pizza_by_id(pizza.id, db)
    pizzas_of_order = order_crud.get_all_pizzas_of_order(read_order, db)
    assert read_pizza.id == pizza.id
    assert read_pizza.pizza_type_id == db_pizza_type.id
    assert read_pizza.order_id == created_order_id
    assert len(pizzas_of_order) == pizzas_of_order_before + 1
    assert order_crud.get_price_of_order(created_order_id, db) == new_pizza_price

    # Arrange: Create beverage_quantity object
    new_beverage_quantity = 2

    new_beverage_name = 'test_beverage'
    new_beverage_price = Decimal('6.2')
    new_beverage_description = 'test_description'
    new_beverage_stock = 10

    db_beverage = beverage_crud.create_beverage(BeverageCreateSchema(name=new_beverage_name,
                                                                     price=new_beverage_price,
                                                                     description=new_beverage_description,
                                                                     stock=new_beverage_stock), db)

    order_beverage_quantity = OrderBeverageQuantityCreateSchema(quantity=new_beverage_quantity,
                                                                beverage_id=db_beverage.id)

    # Act: Add beverage_quantity to database
    order_crud.create_beverage_quantity(read_order, order_beverage_quantity, db)
    read_beverage_quantity = order_crud.get_beverage_quantity_by_id(created_order_id,
                                                                    db_beverage.id,
                                                                    db)

    # Assert: Correct beverage_quantity in database
    total_price = new_pizza_price + new_beverage_price * new_beverage_quantity
    assert read_beverage_quantity.order_id == created_order_id
    assert read_beverage_quantity.beverage_id == db_beverage.id
    assert read_beverage_quantity.quantity == new_beverage_quantity
    assert order_crud.get_price_of_order(created_order_id, db) == total_price

    # Act: Delete pizza from order
    order_crud.delete_pizza_from_order(read_order, read_pizza.id, db)

    # Assert: Pizza deleted successfully
    assert order_crud.get_pizza_by_id(pizza.id, db) is None
    assert order_crud.delete_pizza_from_order(read_order, read_pizza.id, db) is False
    assert order_crud.get_price_of_order(created_order_id, db) == new_beverage_price * new_beverage_quantity

    # Arrange: New beverage_quantity
    update_beverage_quantity = 10

    # Act: Update beverage_quantity
    order_crud.update_beverage_quantity_of_order(created_order_id, db_beverage.id, update_beverage_quantity, db)

    # Assert: Beverage_quantity updated successfully
    assert read_beverage_quantity.quantity == update_beverage_quantity

    # Act: Delete beverage_quantity
    order_crud.delete_beverage_from_order(created_order_id, db_beverage.id, db)

    # Assert: Beverage_quantity deleted successfully
    assert order_crud.get_beverage_quantity_by_id(created_order_id, db_beverage.id, db) is None
    assert order_crud.delete_beverage_from_order(created_order_id, db_beverage.id, db) is False

    # Act: Delete order
    order_crud.delete_order_by_id(created_order_id, db)

    # Assert: Correct number of orders in database after deletion
    orders = order_crud.get_all_orders(db)
    assert len(orders) == number_of_orders_before

    # Assert: Correct order was deleted from database
    deleted_order = order_crud.delete_order_by_id(created_order_id, db)
    assert deleted_order is None

    user_crud.delete_user_by_id(created_user_id, db)
    address_crud.delete_address_by_id(created_address_id, db)
    pt_crud.delete_pizza_type_by_id(db_pizza_type.id, db)
    dough_crud.delete_dough_by_id(db_dough.id, db)
    beverage_crud.delete_beverage_by_id(db_beverage.id, db)
    sauce_crud.delete_sauce_by_id(db_sauce.id, db)
