from pydantic import BaseModel

class TaskBase(BaseModel):
    title: str
    content: str
    priority: int
    user_id: int

class TaskCreate(TaskBase):
    pass

class TaskSchema(TaskBase):
    id: int
    completed: bool
    slug: str

    class Config:
        from_attributes = True  # Заменяем orm_mode на from_attributes для Pydantic V2