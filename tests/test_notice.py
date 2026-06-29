from datetime import datetime
from zoneinfo import ZoneInfo

from tubeguard.notice import format_window, next_watch_window
from tubeguard.policy import DailySchedule, Slot


def schedule():
    return DailySchedule(
        reset_time="06:00",
        hard_stop_time="22:00",
        carry_forward=True,
        slots=[
            Slot("morning", "06:00", "10:00", 1800),
            Slot("afternoon", "14:00", "16:00", 1800),
            Slot("evening", "19:00", "22:00", 1800),
        ],
    )


def test_next_window_before_first_slot_is_morning():
    now = datetime(2026, 6, 15, 5, 30, tzinfo=ZoneInfo("America/New_York"))
    assert format_window(next_watch_window(schedule(), now)) == "6:00 AM – 10:00 AM"


def test_next_window_between_slots_is_next_same_day_slot():
    now = datetime(2026, 6, 15, 10, 1, tzinfo=ZoneInfo("America/New_York"))
    assert format_window(next_watch_window(schedule(), now)) == "2:00 PM – 4:00 PM"


def test_next_window_after_hard_stop_is_tomorrow_first_slot():
    now = datetime(2026, 6, 15, 22, 1, tzinfo=ZoneInfo("America/New_York"))
    window = next_watch_window(schedule(), now)
    assert format_window(window) == "6:00 AM – 10:00 AM"
    assert window.start.date().isoformat() == "2026-06-16"
