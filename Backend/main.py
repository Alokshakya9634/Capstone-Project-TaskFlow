import time
from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import List, Optional

from Backend.database import engine, Base, get_db
from Backend.models import User, Project, Task
from Backend.schemas import (
    UserCreate, UserLogin, UserResponse,
    ProjectCreate, ProjectResponse,
    TaskCreate, TaskUpdate, TaskResponse, QuickAddTask,
    ProjectStatusStats
)
from Backend.algorithm import insertion_sort, binary_search, linear_search
from Backend.parser import parse_task_description

# Initialize Tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="TaskFlow API", version="1.0.0")

# Custom Logging Middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    print(f"[LOG] Method: {request.method} Path: {request.url.path} Completed in: {process_time:.2f}ms Code: {response.status_code}")
    return response

# CORS Configuration
origins = [
    "http://localhost:5500",
    "http://127.0.0.1:5500",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "Accept"],
)

# User Endpoints (Auth)
@app.post("/users/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email is already registered")
    db_user = User(name=user.name, email=user.email, password=user.password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.post("/users/login", response_model=UserResponse)
def login_user(credentials: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == credentials.email, User.password == credentials.password).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return user

@app.get("/users", response_model=List[UserResponse])
def list_users(db: Session = Depends(get_db)):
    return db.query(User).all()

# Project Endpoints
@app.post("/projects", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    owner = db.query(User).filter(User.id == project.owner_id).first()
    if not owner:
        raise HTTPException(status_code=404, detail="Owner User ID not found")
    db_project = Project(title=project.title, owner_id=project.owner_id)
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@app.get("/projects", response_model=List[ProjectResponse])
def list_projects(owner_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(Project)
    if owner_id:
        query = query.filter(Project.owner_id == owner_id)
    return query.all()

@app.get("/projects/stats", response_model=List[ProjectStatusStats])
def get_project_stats(db: Session = Depends(get_db)):
    """Computes project stats directly in SQL query using aggregate functions."""
    results = db.query(
        Project.id.label("project_id"),
        Project.title.label("project_title"),
        func.count(Task.id).label("total_tasks"),
        func.sum(case((Task.status == "todo", 1), else_=0)).label("todo_count"),
        func.sum(case((Task.status == "in_progress", 1), else_=0)).label("in_progress_count"),
        func.sum(case((Task.status == "completed", 1), else_=0)).label("completed_count")
    ).outerjoin(Task, Project.id == Task.project_id).group_by(Project.id, Project.title).all()

    output = []
    for row in results:
        output.append({
            "project_id": row.project_id,
            "project_title": row.project_title,
            "total_tasks": row.total_tasks or 0,
            "todo_count": row.todo_count or 0,
            "in_progress_count": row.in_progress_count or 0,
            "completed_count": row.completed_count or 0,
        })
    return output

# Task Search Endpoint (Section 2 Algorithm Endpoint)
@app.get("/tasks/search")
def search_tasks(title: str, algo: str = "binary", db: Session = Depends(get_db)):
    tasks = db.query(Task).all()
    index = [{"id": t.id, "title": t.title} for t in tasks]

    if algo == "binary":
        insertion_sort(index, key="title")
        idx = binary_search(index, target_value=title, key="title")
    else:
        idx = linear_search(index, target_value=title, key="title")

    if idx == -1:
        raise HTTPException(status_code=404, detail=f"Task with exact title '{title}' not found")

    task_id = index[idx]["id"]
    task = db.query(Task).filter(Task.id == task_id).first()
    return task

# Task CRUD Endpoints
@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == task.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project ID not found")
    
    db_task = Task(
        title=task.title,
        priority=task.priority,
        due_date=task.due_date,
        status=task.status or "todo",
        project_id=task.project_id
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@app.get("/tasks")
def list_tasks(project_id: Optional[int] = None, sort: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Task)
    if project_id:
        query = query.filter(Task.project_id == project_id)
    
    db_tasks = query.all()
    task_dicts = [
        {
            "id": t.id,
            "title": t.title,
            "priority": t.priority,
            "due_date": t.due_date,
            "status": t.status,
            "project_id": t.project_id
        }
        for t in db_tasks
    ]

    if sort == "priority":
        priority_rank = {"low": 1, "medium": 2, "high": 3}
        for td in task_dicts:
            td["_rank"] = priority_rank.get(td["priority"], 2)
        insertion_sort(task_dicts, key="_rank")
        for td in task_dicts:
            del td["_rank"]

    return task_dicts

@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task_update: TaskUpdate, db: Session = Depends(get_db)):
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    update_data = task_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        if value is not None:
            setattr(db_task, key, value)
            
    db.commit()
    db.refresh(db_task)
    return db_task

@app.delete("/tasks/{task_id}", status_code=status.HTTP_200_OK)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(db_task)
    db.commit()
    return {"message": "Task deleted successfully"}

# Section 3: AI Quick-Add Endpoint
@app.post("/tasks/quick-add", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def quick_add_task(payload: QuickAddTask, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == payload.project_id).first()
    if not project:
        raise HTTPException(status_code=422, detail="Project ID does not exist")

    parsed = parse_task_description(payload.description)

    # Validate generated output against TaskCreate schema before persisting
    task_in = TaskCreate(
        title=parsed["title"],
        priority=parsed["priority"],
        due_date=parsed["due_date_hint"],
        status="todo",
        project_id=payload.project_id
    )

    db_task = Task(
        title=task_in.title,
        priority=task_in.priority,
        due_date=task_in.due_date,
        status=task_in.status,
        project_id=task_in.project_id
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task