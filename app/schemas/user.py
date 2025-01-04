from pydantic import BaseModel

class UserBase(BaseModel):
    username: str
    firstname: str
    lastname: str
    age: int

class UserCreate(UserBase):
    pass

class UserSchema(UserBase):
    id: int
    slug: str

    class Config:
        from_attributes = True  # Заменяем orm_mode на from_attributes для Pydantic V2