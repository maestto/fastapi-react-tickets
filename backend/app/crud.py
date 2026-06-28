from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session

from app.enums import PRIORITY_WEIGHT, Priority, Status
from app.models import Ticket, utcnow
from app.schemas import TicketCreate

# Сортировка по приоритету должна идти low < normal < high, а не по алфавиту.
_priority_weight_expr = case(
    {p.value: w for p, w in PRIORITY_WEIGHT.items()},
    value=Ticket.priority,
)


def create_ticket(session: Session, data: TicketCreate) -> Ticket:
    ticket = Ticket(
        title=data.title,
        description=data.description,
        priority=data.priority,
        status=Status.new,
    )
    session.add(ticket)
    session.commit()
    session.refresh(ticket)
    return ticket


def get_ticket(session: Session, ticket_id: int) -> Ticket | None:
    return session.get(Ticket, ticket_id)


def list_tickets(
    session: Session,
    *,
    q: str | None = None,
    status: Status | None = None,
    priority: Priority | None = None,
    sort: str = "created_at",
    order: str = "desc",
    page: int = 1,
    page_size: int = 10,
) -> tuple[list[Ticket], int]:
    stmt = select(Ticket)

    if status is not None:
        stmt = stmt.where(Ticket.status == status)
    if priority is not None:
        stmt = stmt.where(Ticket.priority == priority)
    if q:
        # pylower вместо ilike: встроенный LIKE в SQLite не знает регистр кириллицы.
        pattern = f"%{q.lower()}%"
        stmt = stmt.where(
            or_(
                func.pylower(Ticket.title).like(pattern),
                func.pylower(Ticket.description).like(pattern),
            )
        )

    total = session.scalar(
        select(func.count()).select_from(stmt.order_by(None).subquery())
    )

    sort_column = _priority_weight_expr if sort == "priority" else Ticket.created_at
    sort_column = sort_column.desc() if order == "desc" else sort_column.asc()
    stmt = stmt.order_by(sort_column, Ticket.id.desc())

    offset = (page - 1) * page_size
    stmt = stmt.offset(offset).limit(page_size)

    items = list(session.scalars(stmt).all())
    return items, int(total or 0)


def update_status(session: Session, ticket: Ticket, new_status: Status) -> Ticket:
    ticket.status = new_status
    ticket.updated_at = utcnow()
    session.commit()
    session.refresh(ticket)
    return ticket


def delete_ticket(session: Session, ticket: Ticket) -> None:
    session.delete(ticket)
    session.commit()
