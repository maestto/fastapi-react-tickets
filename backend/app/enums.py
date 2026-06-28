from enum import StrEnum


class Status(StrEnum):
    new = "new"
    in_progress = "in_progress"
    done = "done"


class Priority(StrEnum):
    low = "low"
    normal = "normal"
    high = "high"


# Смысловой вес приоритета для сортировки (а не алфавитный порядок).
PRIORITY_WEIGHT: dict[Priority, int] = {
    Priority.low: 1,
    Priority.normal: 2,
    Priority.high: 3,
}
