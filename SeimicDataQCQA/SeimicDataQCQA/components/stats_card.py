"""
Statistics card components for displaying metrics.
"""

import reflex as rx


def statistics_card(
    title: str,
    value: rx.Var,
    icon: str,
    color: str = "blue",
    subtitle: str = None,
) -> rx.Component:
    """
    Card displaying a single statistic.
    
    Args:
        title: Card title
        value: Statistical value to display
        icon: Icon name
        color: Color scheme
        subtitle: Optional subtitle
    """
    return rx.card(
        rx.vstack(
            rx.hstack(
                rx.icon(icon, size=24, color=rx.color(color, 11)),
                rx.text(title, size="2", color=rx.color("gray", 11)),
                spacing="2",
                align="center",
            ),
            
            rx.text(
                value,
                size="7",
                weight="bold",
                color=rx.color(color, 11),
            ),
            
            rx.cond(
                subtitle is not None,
                rx.text(
                    subtitle,
                    size="1",
                    color=rx.color("gray", 10),
                ),
            ),
            
            spacing="2",
            align="center",
        ),
        width="100%",
    )


def vp_statistics_panel(
    total: rx.Var[int],
    avg_force: rx.Var[float],
    avg_phase: rx.Var[float],
    pass_count: rx.Var[int],
    fail_count: rx.Var[int],
) -> rx.Component:
    """
    Panel displaying VP statistics.
    
    Args:
        total: Total VP records
        avg_force: Average peak force
        avg_phase: Average phase
        pass_count: Number of passing records
        fail_count: Number of failing records
    """
    return rx.vstack(
        rx.heading("VP Statistics", size="4"),
        
        rx.grid(
            statistics_card(
                "Total Records",
                total,
                "hash",
                "blue",
            ),
            
            statistics_card(
                "Average Force",
                f"{avg_force:.1f} lbf",
                "gauge",
                "green",
            ),
            
            statistics_card(
                "Average Phase",
                f"{avg_phase:.2f}°",
                "activity",
                "purple",
            ),
            
            statistics_card(
                "Pass Count",
                pass_count,
                "circle_check",
                "green",
            ),
            
            statistics_card(
                "Fail Count",
                fail_count,
                "circle_x",
                "red",
            ),
            
            columns="5",
            spacing="3",
            width="100%",
        ),
        
        spacing="3",
        width="100%",
    )


def node_statistics_panel(
    total: rx.Var[int],
    avg_tilt: rx.Var[float],
    avg_frequency: rx.Var[float],
    avg_resistance: rx.Var[float],
    pass_count: rx.Var[int],
    fail_count: rx.Var[int],
) -> rx.Component:
    """
    Panel displaying Node statistics.
    
    Args:
        total: Total Node records
        avg_tilt: Average tilt angle
        avg_frequency: Average frequency
        avg_resistance: Average resistance
        pass_count: Number of passing nodes
        fail_count: Number of failing nodes
    """
    return rx.vstack(
        rx.heading("Node Statistics", size="4"),
        
        rx.grid(
            statistics_card(
                "Total Nodes",
                total,
                "hash",
                "blue",
            ),
            
            statistics_card(
                "Avg Tilt",
                f"{avg_tilt:.1f}°",
                "move_diagonal",
                "yellow",
            ),
            
            statistics_card(
                "Avg Frequency",
                f"{avg_frequency:.2f} Hz",
                "radio",
                "purple",
            ),
            
            statistics_card(
                "Avg Resistance",
                f"{avg_resistance:.0f} Ω",
                "zap",
                "orange",
            ),
            
            statistics_card(
                "Pass Count",
                pass_count,
                "circle_check",
                "green",
            ),
            
            statistics_card(
                "Fail Count",
                fail_count,
                "circle_x",
                "red",
            ),
            
            columns="6",
            spacing="3",
            width="100%",
        ),
        
        spacing="3",
        width="100%",
    )


def metric_comparison_card(
    metric_name: str,
    current_value: rx.Var[float],
    previous_value: rx.Var[float],
    unit: str = "",
) -> rx.Component:
    """
    Card showing metric comparison with previous period.
    
    Args:
        metric_name: Name of the metric
        current_value: Current value
        previous_value: Previous value
        unit: Unit of measurement
    """
    change = current_value - previous_value
    change_pct = (change / previous_value * 100) if previous_value != 0 else 0
    is_improvement = change > 0
    
    return rx.card(
        rx.vstack(
            rx.text(metric_name, size="2", color=rx.color("gray", 11)),
            
            rx.text(
                f"{current_value:.2f} {unit}",
                size="6",
                weight="bold",
            ),
            
            rx.hstack(
                rx.cond(
                    is_improvement,
                    rx.icon("trending_up", size=16, color="green"),
                    rx.icon("trending_down", size=16, color="red"),
                ),
                rx.text(
                    f"{change_pct:+.1f}%",
                    size="2",
                    color=rx.cond(is_improvement, "green", "red"),
                ),
                spacing="1",
            ),
            
            rx.text(
                f"vs {previous_value:.2f} {unit}",
                size="1",
                color=rx.color("gray", 10),
            ),
            
            spacing="2",
            align="center",
        ),
        width="100%",
    )


def daily_summary_panel(
    production_date: rx.Var[str],
    vp_total: rx.Var[int],
    node_total: rx.Var[int],
    vp_pass_rate: rx.Var[float],
    node_pass_rate: rx.Var[float],
) -> rx.Component:
    """
    Daily summary panel with key metrics.
    
    Args:
        production_date: Date being displayed
        vp_total: Total VP records
        node_total: Total Node records
        vp_pass_rate: VP pass rate percentage
        node_pass_rate: Node pass rate percentage
    """
    return rx.card(
        rx.vstack(
            rx.heading(f"Daily Summary - {production_date}", size="5"),
            
            rx.divider(),
            
            rx.grid(
                rx.vstack(
                    rx.text("VP Production", size="3", weight="bold"),
                    rx.text(f"{vp_total} records", size="5", color="blue"),
                    rx.text(f"{vp_pass_rate:.1f}% pass rate", size="2"),
                    spacing="1",
                    align="center",
                ),
                
                rx.vstack(
                    rx.text("Node Production", size="3", weight="bold"),
                    rx.text(f"{node_total} nodes", size="5", color="green"),
                    rx.text(f"{node_pass_rate:.1f}% pass rate", size="2"),
                    spacing="1",
                    align="center",
                ),
                
                columns="2",
                spacing="4",
                width="100%",
            ),
            
            spacing="3",
            width="100%",
        ),
        width="100%",
    )
