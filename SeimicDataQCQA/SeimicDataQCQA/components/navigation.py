"""
Navigation controls for date and data browsing.
"""

import reflex as rx


def date_navigation(
    current_date: rx.Var[str],
    on_prev: callable,
    on_next: callable,
    has_prev: rx.Var[bool] = True,
    has_next: rx.Var[bool] = True,
) -> rx.Component:
    """
    Date navigation controls (Previous/Next).
    
    Args:
        current_date: Currently displayed date
        on_prev: Callback for previous date
        on_next: Callback for next date
        has_prev: Whether previous date is available
        has_next: Whether next date is available
    """
    return rx.hstack(
        rx.button(
            rx.icon("chevron_left"),
            "Previous Day",
            on_click=on_prev,
            disabled=~has_prev,
            variant="soft",
            size="2",
        ),
        
        rx.spacer(),
        
        rx.text(
            current_date,
            size="3",
            weight="bold",
        ),
        
        rx.spacer(),
        
        rx.button(
            "Next Day",
            rx.icon("chevron_right"),
            on_click=on_next,
            disabled=~has_next,
            variant="soft",
            size="2",
        ),
        
        width="100%",
        align="center",
    )


def view_selector(
    current_view: rx.Var[str],
    on_change: callable,
) -> rx.Component:
    """
    Selector for different data views.
    
    Args:
        current_view: Currently selected view
        on_change: Callback when view changes
    """
    return rx.hstack(
        rx.text("View:", size="2", weight="bold"),
        
        rx.radio_group(
            ["Dashboard", "VP Data", "Node Data", "Plots", "Import"],
            value=current_view,
            on_change=on_change,
            direction="row",
            spacing="3",
        ),
        
        spacing="3",
        align="center",
    )


def plot_type_selector(
    current_plot: rx.Var[str],
    on_change: callable,
    data_type: str = "vp",
) -> rx.Component:
    """
    Selector for plot types.
    
    Args:
        current_plot: Currently selected plot type
        on_change: Callback when selection changes
        data_type: Type of data ('vp' or 'node')
    """
    vp_plots = [
        "VP Attributes",
        "VP Histograms",
        "VP Activity",
    ]
    
    node_plots = [
        "Node Attributes",
        "Node Histograms",
        "Node Distribution",
    ]
    
    plots = vp_plots if data_type == "vp" else node_plots
    
    return rx.vstack(
        rx.text("Plot Type:", size="2", weight="bold"),
        
        rx.select(
            plots,
            value=current_plot,
            on_change=on_change,
            size="2",
            width="100%",
        ),
        
        spacing="2",
        width="100%",
    )


def quick_filters(
    qc_filter: rx.Var[str],
    on_qc_change: callable,
) -> rx.Component:
    """
    Quick filter controls for data.
    
    Args:
        qc_filter: Current QC status filter
        on_qc_change: Callback when QC filter changes
    """
    return rx.hstack(
        rx.text("Filter:", size="2", weight="bold"),
        
        rx.select(
            ["All", "Pass Only", "Fail Only", "Unknown Only"],
            value=qc_filter,
            on_change=on_qc_change,
            size="2",
        ),
        
        spacing="2",
        align="center",
    )


def breadcrumb_navigation(
    items: list,
) -> rx.Component:
    """
    Breadcrumb navigation for hierarchical views.
    
    Args:
        items: List of (label, link) tuples
    """
    return rx.hstack(
        *[
            rx.hstack(
                rx.link(
                    label,
                    href=link,
                    size="2",
                    color=rx.color("blue", 11) if i < len(items) - 1 else rx.color("gray", 12),
                ),
                rx.cond(
                    i < len(items) - 1,
                    rx.icon("chevron_right", size=16, color=rx.color("gray", 10)),
                ),
                spacing="2",
            )
            for i, (label, link) in enumerate(items)
        ],
        spacing="1",
        align="center",
    )


def data_type_tabs(
    current_tab: rx.Var[str],
    on_change: callable,
) -> rx.Component:
    """
    Tabs for switching between data types.
    
    Args:
        current_tab: Currently active tab
        on_change: Callback when tab changes
    """
    return rx.tabs.root(
        rx.tabs.list(
            rx.tabs.trigger("VP Data", value="vp"),
            rx.tabs.trigger("Node Data", value="node"),
            rx.tabs.trigger("VAPS Data", value="vaps"),
            rx.tabs.trigger("SPS Data", value="sps"),
        ),
        value=current_tab,
        on_change=on_change,
        width="100%",
    )


def toolbar(
    on_refresh: callable,
    on_export: callable,
    on_settings: callable,
) -> rx.Component:
    """
    Toolbar with common actions.
    
    Args:
        on_refresh: Callback for refresh action
        on_export: Callback for export action
        on_settings: Callback for settings action
    """
    return rx.hstack(
        rx.button(
            rx.icon("refresh_cw"),
            "Refresh",
            on_click=on_refresh,
            variant="soft",
            size="2",
        ),
        
        rx.button(
            rx.icon("download"),
            "Export",
            on_click=on_export,
            variant="soft",
            size="2",
        ),
        
        rx.spacer(),
        
        rx.icon_button(
            rx.icon("settings"),
            on_click=on_settings,
            variant="soft",
            size="2",
        ),
        
        spacing="2",
        width="100%",
        align="center",
    )
