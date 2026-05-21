from typing import Optional

from pydantic import BaseModel, Field


class TodoCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, examples=["Buy groceries"])
    completed: bool = False


class TodoRead(BaseModel):
    id: int
    title: str
    completed: bool

    model_config = {"from_attributes": True}


class TodoUpdate(BaseModel):
    """Full replacement update (PUT). Both fields are required."""

    title: str = Field(..., min_length=1, max_length=100, examples=["Buy groceries"])
    completed: bool


class TodoPatch(BaseModel):
    """Partial update (PATCH). All fields are optional."""

    title: Optional[str] = Field(default=None, min_length=1, max_length=100)
    completed: Optional[bool] = None
