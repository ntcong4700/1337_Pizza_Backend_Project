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
