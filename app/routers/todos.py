from fastapi import APIRouter, HTTPException, status
from sqlmodel import select

from app.database import SessionDep
from app.models.todo import Todo
from app.schemas.todo import TodoCreate, TodoPatch, TodoRead, TodoUpdate

router = APIRouter(prefix="/todos", tags=["Todos"])


@router.get("/", response_model=list[TodoRead], summary="List all todos")
def get_todos(session: SessionDep) -> list[Todo]:
    return list(session.exec(select(Todo)).all())


@router.get("/{todo_id}", response_model=TodoRead, summary="Get a single todo")
def get_todo(todo_id: int, session: SessionDep) -> Todo:
    todo = session.get(Todo, todo_id)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found"
        )
    return todo


@router.post(
    "/",
    response_model=TodoRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new todo",
)
def create_todo(todo_data: TodoCreate, session: SessionDep) -> Todo:
    todo = Todo(**todo_data.model_dump())
    session.add(todo)
    session.commit()
    session.refresh(todo)
    return todo


@router.put("/{todo_id}", response_model=TodoRead, summary="Fully update a todo (PUT)")
def update_todo(todo_id: int, todo_data: TodoUpdate, session: SessionDep) -> Todo:
    todo = session.get(Todo, todo_id)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found"
        )
    todo.sqlmodel_update(todo_data)
    session.add(todo)
    session.commit()
    session.refresh(todo)
    return todo


@router.patch(
    "/{todo_id}", response_model=TodoRead, summary="Partially update a todo (PATCH)"
)
def patch_todo(todo_id: int, todo_data: TodoPatch, session: SessionDep) -> Todo:
    todo = session.get(Todo, todo_id)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found"
        )
    update_fields = todo_data.model_dump(exclude_unset=True)
    todo.sqlmodel_update(update_fields)
    session.add(todo)
    session.commit()
    session.refresh(todo)
    return todo


@router.delete(
    "/{todo_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a todo",
)
def delete_todo(todo_id: int, session: SessionDep) -> None:
    todo = session.get(Todo, todo_id)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found"
        )
    session.delete(todo)
    session.commit()
