"""
QC status badge and indicator components.
"""

import reflex as rx


def qc_status_badge(status: rx.Var[str]) -> rx.Component:
    """
    Badge component for QC status with color coding.
    
    Args:
        status: QC status ('PASS', 'FAIL', 'UNKNOWN')
    
    Returns:
        Colored badge component
    """
    return rx.badge(
        status,
        color_scheme=rx.cond(
            status == "PASS",
            "green",
            rx.cond(
                status == "FAIL",
                "red",
                "gray"
            )
        ),
        variant="soft",
        size="2",
    )


def qc_status_icon(status: rx.Var[str]) -> rx.Component:
    """
    Icon indicator for QC status.
    
    Args:
        status: QC status
    
    Returns:
        Colored icon component
    """
    return rx.cond(
        status == "PASS",
        rx.icon("circle_check", color="green", size=20),
        rx.cond(
            status == "FAIL",
            rx.icon("circle_x", color="red", size=20),
            rx.icon("circle_help", color="gray", size=20),
        ),
    )


def qc_summary_card(
    total: rx.Var[int],
    passed: rx.Var[int],
    failed: rx.Var[int],
    unknown: rx.Var[int],
    pass_rate: rx.Var[float],
) -> rx.Component:
    """
    Summary card showing QC statistics.
    
    Args:
        total: Total number of records
        passed: Number of passed records
        failed: Number of failed records
        unknown: Number of unknown records
        pass_rate: Pass rate percentage
    """
    return rx.card(
        rx.vstack(
            rx.heading("QC Summary", size="4"),
            
            # Pass rate gauge
            rx.box(
                rx.heading(
                    f"{pass_rate:.1f}%",
                    size="8",
                    color=rx.cond(
                        pass_rate >= 90,
                        "green",
                        rx.cond(
                            pass_rate >= 75,
                            "yellow",
                            "red"
                        )
                    ),
                ),
                rx.text("Pass Rate", size="2", color=rx.color("gray", 11)),
                text_align="center",
            ),
            
            rx.divider(),
            
            # Breakdown
            rx.hstack(
                rx.vstack(
                    rx.hstack(
                        rx.icon("circle_check", color="green", size=16),
                        rx.text("Pass:", size="2", weight="bold"),
                        spacing="2",
                    ),
                    rx.text(passed, size="3", color="green"),
                    spacing="1",
                    align="center",
                ),
                
                rx.vstack(
                    rx.hstack(
                        rx.icon("circle_x", color="red", size=16),
                        rx.text("Fail:", size="2", weight="bold"),
                        spacing="2",
                    ),
                    rx.text(failed, size="3", color="red"),
                    spacing="1",
                    align="center",
                ),
                
                rx.vstack(
                    rx.hstack(
                        rx.icon("circle_help", color="gray", size=16),
                        rx.text("Unknown:", size="2", weight="bold"),
                        spacing="2",
                    ),
                    rx.text(unknown, size="3", color=rx.color("gray", 11)),
                    spacing="1",
                    align="center",
                ),
                
                spacing="4",
                justify="between",
                width="100%",
            ),
            
            # Total
            rx.box(
                rx.text(
                    f"Total: {total}",
                    size="2",
                    weight="bold",
                    color=rx.color("gray", 12),
                ),
                text_align="center",
            ),
            
            spacing="3",
            width="100%",
        ),
        width="100%",
    )


def qc_threshold_indicator(
    value: rx.Var[float],
    threshold_min: float,
    threshold_max: float,
    label: str,
    unit: str = "",
) -> rx.Component:
    """
    Indicator showing if value is within threshold.
    
    Args:
        value: Current value
        threshold_min: Minimum acceptable value
        threshold_max: Maximum acceptable value
        label: Label for the indicator
        unit: Unit of measurement
    """
    is_pass = (value >= threshold_min) & (value <= threshold_max)
    
    return rx.hstack(
        qc_status_icon(
            rx.cond(is_pass, "PASS", "FAIL")
        ),
        
        rx.vstack(
            rx.text(label, size="2", weight="bold"),
            rx.text(
                f"{value:.2f} {unit}",
                size="3",
                color=rx.cond(
                    is_pass,
                    "green",
                    "red"
                ),
            ),
            rx.text(
                f"Range: {threshold_min} - {threshold_max} {unit}",
                size="1",
                color=rx.color("gray", 10),
            ),
            spacing="1",
        ),
        
        spacing="2",
        align="start",
    )
