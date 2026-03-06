from dataclasses import dataclass, field
from typing import Optional

ROLES = ["Manager", "Waiter", "Chef", "Bartender", "Host"]
SHIFTS = ["Morning", "Afternoon", "Evening"]
DAYS   = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# Minimum staff required per shift for conflict detection
MIN_STAFF = {
    "Morning":   2,
    "Afternoon": 3,
    "Evening":   3,
}


@dataclass
class Staff:
    id: int
    name: str
    role: str
    phone: str = ""
    email: str = ""
    is_active: bool = True


@dataclass
class Shift:
    id: int
    staff_id: int
    staff_name: str
    staff_role: str
    day: str        # e.g. "Monday"
    shift_type: str # "Morning" / "Afternoon" / "Evening"
    week_start: str # ISO date string e.g. "2024-01-01"
    note: str = ""


@dataclass
class Conflict:
    type: str       # "double_booking" | "understaffed"
    message: str
    day: str
    shift_type: str


@dataclass
class WeekSchedule:
    week_start: str
    week_end: str
    shifts: list        # list of Shift
    conflicts: list     # list of Conflict
    staff_list: list    # list of Staff

    def shifts_for(self, day: str, shift_type: str) -> list:
        return [s for s in self.shifts if s.day == day and s.shift_type == shift_type]

    def has_conflict(self, day: str, shift_type: str) -> bool:
        return any(
            c for c in self.conflicts
            if c.day == day and c.shift_type == shift_type
        )