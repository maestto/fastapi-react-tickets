from datetime import UTC, datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_serializer,
    field_validator,
)

from app.enums import Priority, Status


class TicketCreate(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    priority: Priority = Priority.normal

    @field_validator("title", mode="before")
    @classmethod
    def strip_title(cls, v: object) -> object:
        # Тримим до проверки длины, иначе заголовок из пробелов пройдёт.
        return v.strip() if isinstance(v, str) else v

    @field_validator("description", mode="before")
    @classmethod
    def clean_description(cls, v: object) -> object:
        if isinstance(v, str):
            v = v.strip()
            return v or None
        return v


class StatusUpdate(BaseModel):
    status: Status


class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    status: Status
    priority: Priority
    created_at: datetime
    updated_at: datetime

    @field_serializer("created_at", "updated_at")
    def serialize_utc(self, dt: datetime) -> str:
        # SQLite отдаёт время без tzinfo, помечаем UTC и отдаём с суффиксом Z.
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=UTC)
        return dt.astimezone(UTC).isoformat().replace("+00:00", "Z")


class TicketList(BaseModel):
    items: list[TicketRead]
    total: int
    page: int
    page_size: int
