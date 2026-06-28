from fastapi import HTTPException, status


def ticket_not_found(ticket_id: int) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Заявка с id={ticket_id} не найдена",
    )


def done_is_immutable() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="Заявку в статусе 'done' нельзя изменять",
    )


def done_cannot_be_deleted() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="Заявку в статусе 'done' нельзя удалить",
    )
