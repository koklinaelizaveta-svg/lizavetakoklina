from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta
import atexit

app = FastAPI(title="TaskMind API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Task(BaseModel):
    id: int
    user_id: int
    title: str
    estimate_hours: float = Field(ge=0)
    priority: Literal["low", "medium", "high"] = "medium"
    status: Literal["todo", "in_progress", "done"] = "todo"
    due: Optional[datetime] = None

class TaskCreate(BaseModel):
    user_id: int
    title: str
    estimate_hours: float = Field(ge=0)
    priority: Literal["low", "medium", "high"] = "medium"
    due: Optional[datetime] = None

class TaskPatch(BaseModel):
    status: Optional[Literal["todo", "in_progress", "done"]] = None
    title: Optional[str] = None
    priority: Optional[Literal["low", "medium", "high"]] = None

class ForecastResult(BaseModel):
    user_id: int
    on_time_probability: float
    explanation: str

class LoadAnalytics(BaseModel):
    user_id: int
    total_tasks: int
    hours_planned: float
    hours_in_progress: float
    hours_done: float

class NotificationIn(BaseModel):
    user_id: int
    message: str

class NotificationOut(BaseModel):
    success: bool
    echo: NotificationIn

USERS = [
    {"id": 1, "name": "Alice"},
    {"id": 2, "name": "Bob"},
]

TASKS: List[Task] = [
    Task(id=1, user_id=1, title="Подготовить отчёт", estimate_hours=3, priority="high", status="in_progress", due=datetime.utcnow()+timedelta(days=1)),
    Task(id=2, user_id=1, title="Синк с командой", estimate_hours=1, priority="medium", status="todo"),
    Task(id=3, user_id=2, title="Верстка экрана Dashboard", estimate_hours=5, priority="high", status="todo"),
]

def next_task_id() -> int:
    return max([t.id for t in TASKS] + [0]) + 1

SCHEDULER = BackgroundScheduler()

def recalc_analytics():
    print(f"[job] Recalculated analytics at {datetime.utcnow().isoformat()}Z")

SCHEDULER.add_job(recalc_analytics, "interval", hours=1, id="recalc_analytics")
SCHEDULER.start()

@app.get("/users")
def list_users():
    return USERS

@app.get("/tasks", response_model=List[Task])
def get_tasks(user_id: Optional[int] = None, status: Optional[str] = None):
    items = TASKS
    if user_id is not None:
        items = [t for t in items if t.user_id == user_id]
    if status is not None:
        items = [t for t in items if t.status == status]
    return items

@app.post("/tasks", response_model=Task, status_code=201)
def create_task(task: TaskCreate):
    new = Task(id=next_task_id(), **task.model_dump())
    TASKS.append(new)
    return new

@app.patch("/tasks/{task_id}", response_model=Task)
def patch_task(task_id: int, patch: TaskPatch):
    for t in TASKS:
        if t.id == task_id:
            data = t.model_dump()
            upd = patch.model_dump(exclude_none=True)
            data.update(upd)
            updated = Task(**data)
            TASKS[TASKS.index(t)] = updated
            return updated
    raise HTTPException(status_code=404, detail="Task not found")

@app.get("/forecast/{user_id}", response_model=ForecastResult)
def forecast(user_id: int):
    user_tasks = [t for t in TASKS if t.user_id == user_id and t.status != "done"]
    if not user_tasks:
        return ForecastResult(user_id=user_id, on_time_probability=1.0, explanation="Нет активных задач")
    hours = sum(t.estimate_hours for t in user_tasks)
    urgent = sum(1 for t in user_tasks if t.priority == "high")
    prob = max(0.05, min(0.95, 1.0 - (hours/40)*0.5 - urgent*0.1))
    return ForecastResult(user_id=user_id, on_time_probability=round(prob, 2), explanation=f"Активных задач: {len(user_tasks)}, часов: {hours}, срочных: {urgent}")

@app.get("/analytics/load", response_model=List[LoadAnalytics])
def analytics_load():
    result = []
    for u in USERS:
        uid = u["id"]
        tasks = [t for t in TASKS if t.user_id == uid]
        res = LoadAnalytics(
            user_id=uid,
            total_tasks=len(tasks),
            hours_planned=sum(t.estimate_hours for t in tasks if t.status in ("todo", "in_progress")),
            hours_in_progress=sum(t.estimate_hours for t in tasks if t.status == "in_progress"),
            hours_done=sum(t.estimate_hours for t in tasks if t.status == "done"),
        )
        result.append(res)
    return result

@app.post("/notifications/send", response_model=NotificationOut)
def notifications_send(payload: NotificationIn):
    return NotificationOut(success=True, echo=payload)

@atexit.register
def _shutdown():
    if SCHEDULER:
        SCHEDULER.shutdown(wait=False)
