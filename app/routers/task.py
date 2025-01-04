from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..models.task import Task
from ..schemas.task import TaskCreate, TaskSchema
from ..db.database import get_db

router = APIRouter(prefix="/task", tags=["task"])

@router.get("/", response_model=list[TaskSchema])
def all_tasks(db: Session = Depends(get_db)):
    tasks = db.query(Task).all()
    return tasks

@router.get("/{task_id}", response_model=TaskSchema)  # Используем TaskSchema
def task_by_id(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.post("/", response_model=TaskSchema, status_code=status.HTTP_201_CREATED)  # Используем TaskSchema
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    db_task = Task(**task.dict(), slug=task.title.lower().replace(" ", "-"))
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task  # FastAPI автоматически преобразует SQLAlchemy-модель в TaskSchema

@router.put("/{task_id}", response_model=TaskSchema)  # Используем TaskSchema
def update_task(task_id: int, task: TaskCreate, db: Session = Depends(get_db)):
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if db_task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    for key, value in task.dict().items():
        setattr(db_task, key, value)
    db.commit()
    db.refresh(db_task)
    return db_task  # FastAPI автоматически преобразует SQLAlchemy-модель в TaskSchema

@router.delete("/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if db_task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(db_task)
    db.commit()
    return {"message": "Task deleted"}