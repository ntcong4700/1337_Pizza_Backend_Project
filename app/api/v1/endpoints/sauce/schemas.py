import uuid

from pydantic import BaseModel


class SauceCreateSchema(BaseModel):
    name: str
    price: float = 2.5
    description: str = 'Default description for sauce'
    stock: int = 10

    class Config:
        orm_mode = True


class SauceSchema(BaseModel):
    id: uuid.UUID
    name: str
    price: float
    description: str
    stock: int

    class Config:
        orm_mode = True


class SauceListItemSchema(BaseModel):
    id: uuid.UUID
    name: str
    price: float
    description: str

    class Config:
        orm_mode = True
