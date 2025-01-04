from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..models.user import User
from ..models.task import Task
from ..schemas.user import UserCreate, UserSchema  # Импортируем UserSchema
from ..schemas.task import TaskSchema  # Импортируем TaskSchema
from ..db.database import get_db

router = APIRouter(prefix="/user", tags=["user"])


@router.get("/", response_model=list[UserSchema])  # Используем UserSchema
def all_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users


@router.get("/{user_id}", response_model=UserSchema)  # Используем UserSchema
def user_by_id(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.post("/", response_model=UserSchema, status_code=status.HTTP_201_CREATED)  # Используем UserSchema
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = User(**user.dict(), slug=user.username.lower().replace(" ", "-"))
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@router.put("/{user_id}", response_model=UserSchema)  # Используем UserSchema
def update_user(user_id: int, user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    for key, value in user.dict().items():
        setattr(db_user, key, value)
    db.commit()
    db.refresh(db_user)
    return db_user


@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    # Удаляем связанные задачи
    tasks = db.query(Task).filter(Task.user_id == user_id).all()
    for task in tasks:
        db.delete(task)
    db.commit()

    # Удаляем пользователя
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()
    return {"message": "User and related tasks deleted successfully"}


@router.get("/{user_id}/tasks", response_model=list[TaskSchema])  # Используем TaskSchema
def tasks_by_user_id(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user.tasks
