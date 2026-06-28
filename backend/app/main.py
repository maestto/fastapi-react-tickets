from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Query, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app import crud, errors
from app.auth import require_admin
from app.db import get_session, init_db
from app.enums import Priority, Status
from app.schemas import StatusUpdate, TicketCreate, TicketList, TicketRead


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Учёт внутренних заявок", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

SessionDep = Annotated[Session, Depends(get_session)]


@app.get("/auth/me")
def auth_me(username: Annotated[str, Depends(require_admin)]) -> dict[str, str]:
    # Нужен фронту, чтобы проверить креды при входе, а не при первом удалении.
    return {"username": username}


@app.post("/tickets", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
def create_ticket(data: TicketCreate, session: SessionDep) -> TicketRead:
    return crud.create_ticket(session, data)


@app.get("/tickets", response_model=TicketList)
def list_tickets(
    session: SessionDep,
    q: str | None = None,
    status: Status | None = None,
    priority: Priority | None = None,
    sort: str = Query("created_at", pattern="^(created_at|priority)$"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
) -> TicketList:
    items, total = crud.list_tickets(
        session,
        q=q,
        status=status,
        priority=priority,
        sort=sort,
        order=order,
        page=page,
        page_size=page_size,
    )
    return TicketList(items=items, total=total, page=page, page_size=page_size)


@app.patch("/tickets/{ticket_id}/status", response_model=TicketRead)
def update_ticket_status(
    ticket_id: int, data: StatusUpdate, session: SessionDep
) -> TicketRead:
    ticket = crud.get_ticket(session, ticket_id)
    if ticket is None:
        raise errors.ticket_not_found(ticket_id)
    if ticket.status == Status.done:
        raise errors.done_is_immutable()
    return crud.update_status(session, ticket, data.status)


@app.delete("/tickets/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(
    ticket_id: int,
    session: SessionDep,
    _admin: Annotated[str, Depends(require_admin)],
) -> None:
    ticket = crud.get_ticket(session, ticket_id)
    if ticket is None:
        raise errors.ticket_not_found(ticket_id)
    # done нельзя удалять даже админу, см. бизнес-правила в README.
    if ticket.status == Status.done:
        raise errors.done_cannot_be_deleted()
    crud.delete_ticket(session, ticket)
