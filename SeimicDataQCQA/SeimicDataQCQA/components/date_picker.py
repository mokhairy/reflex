"""
Enhanced date picker component with calendar and available dates.
"""

import reflex as rx
from datetime import date, timedelta
from typing import List


def enhanced_date_picker(
    current_date: rx.Var[str],
    available_dates: rx.Var[List[str]],
    on_change: callable,
) -> rx.Component:
    """
    Enhanced date picker with navigation and available dates display.
    
    Args:
        current_date: Currently selected date (YYYY-MM-DD format)
        available_dates: List of dates with data
        on_change: Callback when date changes
    """
    return rx.vstack(
        rx.heading("Production Date", size="5"),
        
        # Date input with calendar
        rx.input(
            type="date",
            value=current_date,
            on_change=on_change,
            width="100%",
            size="3",
        ),
        
        # Available dates info
        rx.cond(
            available_dates.length() > 0,
            rx.hstack(
                rx.icon("calendar_check", size=16),
                rx.text(
                    f"{available_dates.length()} dates with data",
                    size="2",
                    color=rx.color("gray", 11),
                ),
                spacing="2",
            ),
        ),
        
        spacing="3",
        width="100%",
    )


def date_range_picker(
    start_date: rx.Var[str],
    end_date: rx.Var[str],
    on_start_change: callable,
    on_end_change: callable,
) -> rx.Component:
    """
    Date range picker for multi-day queries.
    
    Args:
        start_date: Start date
        end_date: End date
        on_start_change: Callback for start date change
        on_end_change: Callback for end date change
    """
    return rx.vstack(
        rx.heading("Date Range", size="5"),
        
        # Start date
        rx.vstack(
            rx.text("From:", size="2", color=rx.color("gray", 11)),
            rx.input(
                type="date",
                value=start_date,
                on_change=on_start_change,
                width="100%",
                size="2",
            ),
            spacing="1",
        ),
        
        # End date
        rx.vstack(
            rx.text("To:", size="2", color=rx.color("gray", 11)),
            rx.input(
                type="date",
                value=end_date,
                on_change=on_end_change,
                width="100%",
                size="2",
            ),
            spacing="1",
        ),
        
        spacing="3",
        width="100%",
    )
