from typing import Optional

from sqlmodel import Field, SQLModel


class Todo(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(
        max_length=100
    )  # fixed: was Field(le=100) which is a numeric constraint
    completed: bool = Field(default=False)
