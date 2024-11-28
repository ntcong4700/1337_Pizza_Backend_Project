import app.api.v1.endpoints.order.crud as order_crud
from app.api.v1.endpoints.order.schemas import OrderCreateSchema

import pytest

import app.api.v1.endpoints.user.crud as user_crud
from app.api.v1.endpoints.user.schemas import UserCreateSchema

import app.api.v1.endpoints.order.address.crud as address_crud
from app.api.v1.endpoints.order.address.schemas import AddressCreateSchema

from app.database.connection import SessionLocal

@pytest.fixture(scope='module')
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_order_crd(db):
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

    # Assert: Correct order was stored in database
    assert read_order.id == created_order_id

    # Act: Delete order
    order_crud.delete_order_by_id(created_order_id, db)

    # Assert: Correct number of orders in database after deletion
    orders = order_crud.get_all_orders(db)
    assert len(orders) == number_of_orders_before

    # Assert: Correct order was deleted from database
    deleted_order = order_crud.delete_order_by_id(created_order_id, db)
    assert deleted_order is None

    # Act: delete user
    user_crud.delete_user_by_id(created_user_id, db)

    # Assert: deleted user from database
    deleted_user = user_crud.get_user_by_id(created_user_id, db)
    assert deleted_user is None

    # Act: delete address
    address_crud.delete_address_by_id(created_address_id, db)

    # Assert: deleted address from database
    deleted_address = address_crud.delete_address_by_id(created_address_id, db)
    assert deleted_address is None


"""import pytest
import app.api.v1.endpoints.order.address.crud as address_crud
from app.api.v1.endpoints.order.address.schemas import AddressCreateSchema
from tests.integration.api.v1.test_topping import generate_random_name
from tests.integration.api.v1.test_pizza_type import create_pizza_type
import app.api.v1.endpoints.order.stock_logic.stock_ingredients_crud as stock_ingredient_crud
import app.api.v1.endpoints.pizza_type.crud as crud_pizza_type
import app.api.v1.endpoints.order.stock_logic.stock_beverage_crud as stock_beverage_crud
import app.api.v1.endpoints.order.crud as order_crud
from app.api.v1.endpoints.order.schemas import OrderCreateSchema
import app.api.v1.endpoints.order.schemas as order_schema

from app.database.connection import SessionLocal
from tests.integration.api.v1.test_beverage import create_beverage
from tests.integration.api.v1.test_user import create_user
from app.database.models import OrderStatus


@pytest.fixture()
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_address_crud(db):
    # create test
    # arrange
    address_entity_map = {
        'street': generate_random_name(),
        'post_code': generate_random_name(),
        'house_number': 4,
        'country': generate_random_name(),
        'town': generate_random_name(),
        'first_name': generate_random_name(),
        'last_name': generate_random_name(),
    }
    number_of_address = len(address_crud.get_all_addresses(db))
    address_schema = AddressCreateSchema(**address_entity_map)
    # act
    address_entity = address_crud.create_address(address_schema, db)
    assert number_of_address + 1 == len(address_crud.get_all_addresses(db))
    # update test
    # arrange
    address_schema.street = 'test1'
    new_schema = address_schema
    # act
    new_entity = address_crud.update_address(address_entity, new_schema, db)
    # assert
    assert new_entity.id == address_entity.id
    # delete test
    # act
    address_crud.delete_address_by_id(address_entity.id, db)
    # assert
    assert number_of_address == len(address_crud.get_all_addresses(db))


def test_stock_logic(db):
    # test stock is available
    # arrange
    entity_pizza_type = create_pizza_type(db)
    entity_pizza_type.dough.stock = 0
    # act
    stock_available: bool = stock_ingredient_crud.ingredients_are_available(entity_pizza_type)
    # assert
    assert stock_available is False
    entity_pizza_type.dough.stock = 17
    stock_available: bool = stock_ingredient_crud.ingredients_are_available(entity_pizza_type)
    # assert
    assert stock_available is True
    # test increase stock
    # act
    stock_ingredient_crud.increase_stock_of_ingredients(entity_pizza_type, db)
    # assert
    assert 18 == entity_pizza_type.dough.stock
    # test decrease stock
    # act
    stock_ingredient_crud.reduce_stock_of_ingredients(entity_pizza_type, db)
    # assert
    assert 17 == entity_pizza_type.dough.stock
    crud_pizza_type.delete_pizza_type_by_id(entity_pizza_type.id, db)


def test_beverage_stock_logic(db):
    # test is available
    # arrange
    beverage_entity = create_beverage(db)
    # act
    is_beverage_available: bool = stock_beverage_crud.beverage_is_available(beverage_entity.id, 2, db)
    # assert
    assert is_beverage_available is True
    # act
    is_beverage_available: bool = stock_beverage_crud.beverage_is_available(beverage_entity.id, 19, db)
    # assert
    assert is_beverage_available is False
    # test change quantity
    # act
    check: bool = stock_beverage_crud.change_stock_of_beverage(beverage_entity.id, 1, db)
    assert check is True
    check = stock_beverage_crud.change_stock_of_beverage(beverage_entity.id, 23, db)
    assert check is False


def test_crud_order(db):
    # create order
    # arrange
    user_entity = create_user(db)
    number_of_order_before_creation = len(order_crud.get_all_orders(db))

    order_map = {
        'address': create_address_schema(db),
        'user_id': user_entity.id,
    }
    schema_order = OrderCreateSchema(**order_map)
    # act
    entity_order = order_crud.create_order(schema_order, db)
    assert number_of_order_before_creation + 1 == len(order_crud.get_all_orders(db))
    # update order
    # act
    new_order = order_crud.update_order_status(entity_order, OrderStatus.IN_DELIVERY, db)
    # assert
    assert new_order.order_status == OrderStatus.IN_DELIVERY

    # create pizza test
    # arrange
    pizza_type_entity = create_pizza_type(db)
    # act
    pizza_entity = order_crud.create_pizza(pizza_type_entity, db)
    # assert
    assert order_crud.get_pizza_by_id(pizza_entity.id, db) is not None
    # add pizza to order
    # act
    pizza_entity_in_order = order_crud.add_pizza_to_order(new_order, pizza_type_entity, db)
    # assert
    assert pizza_entity_in_order is not None
    # read all pizza of an order
    # act
    number_of_order = len(order_crud.get_all_pizzas_of_order(new_order, db))
    # assert
    assert number_of_order == 1
    # delete pizza from order
    # act
    is_pizza_from_order_deleted = order_crud.delete_pizza_from_order(new_order, pizza_entity_in_order.id, db)
    # assert
    assert is_pizza_from_order_deleted is True
    # test create beverage quantity
    # arrange
    number_of_beverage_in_order = len(order_crud.get_joined_beverage_quantities_by_order(new_order.id, db))
    beverage_entity = create_beverage(db)
    order_map = {
        'quantity': 5,
        'beverage_id': beverage_entity.id,
    }
    schema_beverage_quantity = order_schema.OrderBeverageQuantityCreateSchema(**order_map)
    # act
    order_crud.create_beverage_quantity(new_order, schema_beverage_quantity, db)
    # assert
    assert order_crud.get_beverage_quantity_by_id(new_order.id, beverage_entity.id, db) is not None
    assert number_of_beverage_in_order + 1 == len(order_crud.get_joined_beverage_quantities_by_order(new_order.id, db))
    # update beverage_quantity_per_order
    # act
    new_beverage_entity = order_crud.update_beverage_quantity_of_order(new_order.id, beverage_entity.id, 8, db)
    # assert
    assert new_beverage_entity is not None and new_beverage_entity.quantity == 8
    # delete beverage from order
    # act
    order_crud.delete_beverage_from_order(new_order.id, beverage_entity.id, db)
    # assert
    assert number_of_beverage_in_order == len(order_crud.get_joined_beverage_quantities_by_order(new_order.id, db))
    # delete order
    # act
    order_crud.delete_order_by_id(entity_order.id, db)
    # assert
    assert number_of_order_before_creation == len(order_crud.get_all_orders(db))


def create_address_schema(db) -> AddressCreateSchema:
    address_entity_map = {
        'street': generate_random_name(),
        'post_code': generate_random_name(),
        'house_number': 4,
        'country': generate_random_name(),
        'town': generate_random_name(),
        'first_name': generate_random_name(),
        'last_name': generate_random_name(),
    }
    address_schema = AddressCreateSchema(**address_entity_map)
    address_crud.create_address(address_schema, db)
    return address_schema"""
