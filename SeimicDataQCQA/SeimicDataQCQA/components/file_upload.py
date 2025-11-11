"""
File upload component with drag-drop support.
"""

import reflex as rx
from typing import List


def file_upload_component(
    accepted_types: List[str] = [".csv", ".txt", ".dat"],
    max_size_mb: int = 50,
) -> rx.Component:
    """
    File upload component with drag-drop support.
    
    Args:
        accepted_types: List of accepted file extensions
        max_size_mb: Maximum file size in MB
    """
    return rx.vstack(
        rx.heading("Import Data File", size="5"),
        
        # Upload area
        rx.upload(
            rx.vstack(
                rx.button(
                    "Select File",
                    color_scheme="blue",
                    size="3",
                ),
                rx.text(
                    "or drag and drop",
                    size="2",
                    color=rx.color("gray", 11),
                ),
                spacing="2",
            ),
            id="file_upload",
            multiple=False,
            accept={ext: [] for ext in accepted_types},
            max_files=1,
            max_size=max_size_mb * 1024 * 1024,
            border=f"2px dashed {rx.color('gray', 7)}",
            padding="2em",
            border_radius="lg",
        ),
        
        # File info display
        rx.cond(
            rx.selected_files("file_upload"),
            rx.vstack(
                rx.text("Selected file:", size="2", weight="bold"),
                rx.foreach(
                    rx.selected_files("file_upload"),
                    lambda file: rx.hstack(
                        rx.icon("file_text", size=16),
                        rx.text(file, size="2"),
                        spacing="2",
                    ),
                ),
                spacing="2",
                width="100%",
            ),
        ),
        
        # Upload button (placeholder - integrate with import state later)
        rx.text(
            "File upload integration coming soon",
            size="2",
            color=rx.color("gray", 10),
        ),
        
        # Accepted formats info
        rx.text(
            f"Accepted formats: {', '.join(accepted_types)}",
            size="1",
            color=rx.color("gray", 10),
        ),
        rx.text(
            f"Max size: {max_size_mb} MB",
            size="1",
            color=rx.color("gray", 10),
        ),
        
        spacing="3",
        width="100%",
    )


def file_type_selector(
    current_type: rx.Var[str],
    on_change: callable,
) -> rx.Component:
    """
    Selector for file type (VP, VAPS, Node, SPS).
    
    Args:
        current_type: Currently selected file type
        on_change: Callback when selection changes
    """
    return rx.vstack(
        rx.text("File Type:", size="2", weight="bold"),
        rx.select(
            ["VP", "VAPS", "Node Quantum", "SPS"],
            value=current_type,
            on_change=on_change,
            size="3",
            width="100%",
        ),
        spacing="2",
        width="100%",
    )


def import_configuration(
    production_date: rx.Var[str],
    project_name: rx.Var[str],
    on_date_change: callable,
    on_project_change: callable,
) -> rx.Component:
    """
    Configuration options for file import.
    
    Args:
        production_date: Production date for imported data
        project_name: Project name
        on_date_change: Callback for date change
        on_project_change: Callback for project name change
    """
    return rx.vstack(
        rx.heading("Import Configuration", size="4"),
        
        # Production date
        rx.vstack(
            rx.text("Production Date:", size="2", weight="bold"),
            rx.input(
                type="date",
                value=production_date,
                on_change=on_date_change,
                size="2",
                width="100%",
            ),
            spacing="1",
            width="100%",
        ),
        
        # Project name
        rx.vstack(
            rx.text("Project Name:", size="2", weight="bold"),
            rx.input(
                placeholder="e.g., 25BB",
                value=project_name,
                on_change=on_project_change,
                size="2",
                width="100%",
            ),
            spacing="1",
            width="100%",
        ),
        
        spacing="3",
        width="100%",
    )
