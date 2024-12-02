import pytest

import app.api.v1.endpoints.user.crud as user_crud
from app.api.v1.endpoints.user.schemas import UserCreateSchema
from app.database.connection import SessionLocal

from app.main import app


@pytest.fixture(scope='module')
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope='module')
def test_app():
    return app


def test_user_create_read_update_delete(db):
    new_user_name = 'test_user'
    number_of_users_before = len(user_crud.get_all_users(db))

    # Arrange: Instantiate a new user object
    user = UserCreateSchema(username=new_user_name)

    # Act: Add user to database
    db_user = user_crud.create_user(user, db)
    created_user_id = db_user.id

    # Assert: One more user in database
    users = user_crud.get_all_users(db)
    assert len(users) == number_of_users_before + 1

    # Act: Re-read user from database
    read_user = user_crud.get_user_by_id(created_user_id, db)
    read_user_name = user_crud.get_user_by_username(new_user_name, db)

    # Assert: Correct user was stored in database
    assert read_user.id == created_user_id
    assert read_user.username == new_user_name
    assert read_user_name.username == new_user_name

    # Act: Get order history
    user_crud.get_order_history_of_user(db_user.id, db)

    # Assert:

    # Act: Get open order
    user_crud.get_open_orders_of_user(db_user.id, db)

    # Assert:

    # Act: Get not completed order
    user_crud.get_all_not_completed_orders(db)

    # Assert:

    # Arrange: data for update user
    user_update_name = 'test_update_user'
    user_update = UserCreateSchema(username=user_update_name)

    # Act: update user
    user_crud.update_user(read_user, user_update, db)

    # Assert: user updated successfully
    read_user = user_crud.get_user_by_id(created_user_id, db)
    assert read_user.username == user_update_name

    # Act: Delete user
    user_crud.delete_user_by_id(created_user_id, db)

    # Assert: Correct number of users in database after deletion
    users = user_crud.get_all_users(db)
    assert len(users) == number_of_users_before

    # Assert: Correct user was deleted from database
    deleted_user = user_crud.get_user_by_id(created_user_id, db)
    assert deleted_user is None
