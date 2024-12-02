import pytest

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


def test_address_crd(db):
    new_street = 'test_street'
    new_post_code = 'test_postcode'
    new_house_number = 39
    new_country = 'test_country'
    new_town = 'test_town'
    new_first_name = 'test_first_name'
    new_last_name = 'test_last_name'
    number_of_address_before = len(address_crud.get_all_addresses(db))

    # Arrange: Instantiate a new address object
    address = AddressCreateSchema(street=new_street, post_code=new_post_code,
                                  house_number=new_house_number, country=new_country,
                                  town=new_town, first_name=new_first_name, last_name=new_last_name)

    # Act: Add address to database
    db_address = address_crud.create_address(address, db)
    created_address_id = db_address.id

    # Assert: One more address in database
    addresses = address_crud.get_all_addresses(db)
    assert len(addresses) == number_of_address_before + 1

    # Act: Re-read address from database
    read_address = address_crud.get_address_by_id(created_address_id, db)

    # Assert: Correct address was stored in database
    assert read_address.id == created_address_id
    assert read_address.street == new_street
    assert read_address.post_code == new_post_code
    assert read_address.house_number == new_house_number
    assert read_address.country == new_country
    assert read_address.town == new_town
    assert read_address.first_name == new_first_name
    assert read_address.last_name == new_last_name

    # Arrange: Data for update address
    update_street = 'test_update_street'
    update_post_code = 'test_update_postcode'
    update_house_number = 30
    update_country = 'test_update_country'
    update_town = 'test_update_town'
    update_first_name = 'test_update_first_name'
    update_last_name = 'test_update_last_name'

    # Act: Update address
    address_crud.update_address(read_address,
                                AddressCreateSchema(street=update_street, post_code=update_post_code,
                                                    house_number=update_house_number,
                                                    country=update_country,
                                                    town=update_town, first_name=update_first_name,
                                                    last_name=update_last_name),
                                db)

    # Assert: Address updated successfully
    assert read_address.street == update_street
    assert read_address.post_code == update_post_code
    assert read_address.house_number == update_house_number
    assert read_address.country == update_country
    assert read_address.town == update_town
    assert read_address.first_name == update_first_name
    assert read_address.last_name == update_last_name

    # Act: Delete address
    address_crud.delete_address_by_id(created_address_id, db)

    # Assert: Correct number of address in database after deletion
    addresses = address_crud.get_all_addresses(db)
    assert len(addresses) == number_of_address_before

    # Assert: Correct address was deleted from database
    deleted_address = address_crud.delete_address_by_id(created_address_id, db)
    assert deleted_address is None
