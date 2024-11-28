import app.api.v1.endpoints.dough.crud as dough_crud
from app.api.v1.endpoints.dough.schemas import DoughCreateSchema

from tests.integration.api.v1.test_user import db   # noqa: F401

from decimal import Decimal

def test_dough_crd(db):     # noqa: F811
    new_dough_name = 'test_dough'
    new_dough_price = Decimal('5.2')
    new_dough_description = 'test_dough_description'
    new_stock = 10
    number_of_dough_before = len(dough_crud.get_all_doughs(db))

    # Arrange: Instantiate a new dough object
    dough = DoughCreateSchema(name=new_dough_name, price=new_dough_price,
                              description=new_dough_description, stock=new_stock)

    # Act: Add dough to database
    db_dough = dough_crud.create_dough(dough, db)
    created_dough_id = db_dough.id

    # Assert: One more dough in database
    doughs = dough_crud.get_all_doughs(db)
    assert len(doughs) == number_of_dough_before + 1

    # Act: Re-read dough from database
    read_dough = dough_crud.get_dough_by_id(created_dough_id, db)

    # Assert: Correct dough was stored in database
    assert read_dough.id == created_dough_id
    assert read_dough.name == new_dough_name
    assert read_dough.price == new_dough_price
    assert read_dough.description == new_dough_description
    assert read_dough.stock == new_stock

    # Act: Delete dough
    dough_crud.delete_dough_by_id(created_dough_id, db)

    # Assert: Correct number of users in database after deletion
    doughs = dough_crud.get_all_doughs(db)
    assert len(doughs) == number_of_dough_before

    # Assert: Correct user was deleted from database
    deleted_dough = dough_crud.get_dough_by_id(created_dough_id, db)
    assert deleted_dough is None


"""import pytest
from app.database.connection import SessionLocal
from tests.integration.api.v1.test_topping import generate_random_name
from app.api.v1.endpoints.dough.schemas import DoughCreateSchema
import app.api.v1.endpoints.dough.crud as crud_dough
from decimal import Decimal


@pytest.fixture()
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_crud_dough(db):
    # arrange
    name = generate_random_name()
    dough_test = {
        'name': name,
        'price': Decimal(5.2),
        'description': 'test',
        'stock': 12,
    }
    dough_test_schema = DoughCreateSchema(**dough_test)
    number_of_dough = len(crud_dough.get_all_doughs(db))
    # act
    created_dough_entity = crud_dough.create_dough(dough_test_schema, db)
    # assert
    assert number_of_dough + 1 == len(crud_dough.get_all_doughs(db))
    # test update dough
    # arrange
    new_schema_dough = dough_test_schema
    new_schema_dough.stock = 14
    # act
    new_entity_dough = crud_dough.update_dough(created_dough_entity, new_schema_dough, db)
    # assert
    assert new_entity_dough.stock == 14
    # test read
    entity_doug_by_name = crud_dough.get_dough_by_name(name, db)
    # assert
    assert entity_doug_by_name.name == name
    # test delete
    # act
    crud_dough.delete_dough_by_id(created_dough_entity.id, db)
    print(number_of_dough)
    assert number_of_dough == len(crud_dough.get_all_doughs(db))
    # test not existing dough
    none_entity = crud_dough.get_dough_by_name('not exited name ', db)
    assert none_entity is None"""
