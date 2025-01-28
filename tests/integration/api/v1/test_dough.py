import app.api.v1.endpoints.dough.crud as dough_crud
from app.api.v1.endpoints.dough.schemas import DoughCreateSchema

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


def test_dough_crud(db):
    new_dough_name = 'test_dough'
    new_price = Decimal('5.2')
    new_description = 'test_dough_description'
    new_stock = 10
    number_of_doughs_before = len(dough_crud.get_all_doughs(db))

    # Arrange: Instantiate a new dough object
    dough = DoughCreateSchema(name=new_dough_name, price=new_price,
                              description=new_description, stock=new_stock)

    # Act: Add dough to database
    db_dough = dough_crud.create_dough(dough, db)
    created_dough_id = db_dough.id

    # Assert: One more dough in database
    doughs = dough_crud.get_all_doughs(db)
    assert len(doughs) == number_of_doughs_before + 1

    # Act: Re-read dough from database
    read_dough = dough_crud.get_dough_by_id(created_dough_id, db)
    read_dough_name = dough_crud.get_dough_by_name(new_dough_name, db)

    # Assert: Correct dough was stored in database
    assert read_dough.id == created_dough_id
    assert read_dough.name == new_dough_name
    assert read_dough.price == new_price
    assert read_dough.description == new_description
    assert read_dough.stock == new_stock
    assert read_dough_name.name == new_dough_name

    # Arrange: Data for update dough
    update_dough_name = 'test_update_dough'
    update_price = Decimal('9.2')
    update_description = 'test_update_dough_description'
    update_stock = 20

    # Act: Update dough
    dough_crud.update_dough(read_dough,
                            DoughCreateSchema(name=update_dough_name,
                                              price=update_price,
                                              description=update_description,
                                              stock=update_stock),
                            db)

    # Assert: Dough updated successfully
    assert read_dough.name == update_dough_name
    assert read_dough.price == update_price
    assert read_dough.description == update_description
    assert read_dough.stock == update_stock

    # Act: Delete dough
    dough_crud.delete_dough_by_id(created_dough_id, db)

    # Assert: Correct number of users in database after deletion
    doughs = dough_crud.get_all_doughs(db)
    assert len(doughs) == number_of_doughs_before

    # Assert: Correct dough was deleted from database
    deleted_dough = dough_crud.get_dough_by_id(created_dough_id, db)
    assert deleted_dough is None
