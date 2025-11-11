"""
Import progress and status components.
"""

import reflex as rx


def import_progress_bar(
    progress: rx.Var[int],
    status_message: rx.Var[str],
    is_importing: rx.Var[bool],
) -> rx.Component:
    """
    Progress bar for file import operations.
    
    Args:
        progress: Progress percentage (0-100)
        status_message: Current status message
        is_importing: Whether import is in progress
    """
    return rx.cond(
        is_importing,
        rx.vstack(
            rx.hstack(
                rx.spinner(size="2"),
                rx.text(status_message, size="2", weight="bold"),
                spacing="2",
            ),
            
            rx.progress(
                value=progress,
                max=100,
                width="100%",
                height="8px",
            ),
            
            rx.text(
                f"{progress}% complete",
                size="1",
                color=rx.color("gray", 11),
            ),
            
            spacing="2",
            width="100%",
        ),
    )


def import_result_card(
    success: rx.Var[bool],
    file_name: rx.Var[str],
    records_imported: rx.Var[int],
    validation_report: rx.Var[dict],
) -> rx.Component:
    """
    Card showing import results and validation.
    
    Args:
        success: Whether import was successful
        file_name: Name of imported file
        records_imported: Number of records imported
        validation_report: Validation report dictionary
    """
    return rx.card(
        rx.vstack(
            # Success/Failure header
            rx.cond(
                success,
                rx.hstack(
                    rx.icon("circle_check", color="green", size=24),
                    rx.heading("Import Successful", size="4", color="green"),
                    spacing="2",
                ),
                rx.hstack(
                    rx.icon("circle_x", color="red", size=24),
                    rx.heading("Import Failed", size="4", color="red"),
                    spacing="2",
                ),
            ),
            
            rx.divider(),
            
            # File info
            rx.vstack(
                rx.hstack(
                    rx.text("File:", size="2", weight="bold"),
                    rx.text(file_name, size="2"),
                    spacing="2",
                ),
                rx.hstack(
                    rx.text("Records:", size="2", weight="bold"),
                    rx.text(records_imported, size="2"),
                    spacing="2",
                ),
                spacing="2",
                align="start",
                width="100%",
            ),
            
            spacing="3",
            width="100%",
        ),
        width="100%",
    )


def batch_import_progress(
    total_files: rx.Var[int],
    completed_files: rx.Var[int],
    current_file: rx.Var[str],
    current_progress: rx.Var[int],
) -> rx.Component:
    """
    Progress indicator for batch file import.
    
    Args:
        total_files: Total number of files to import
        completed_files: Number of completed files
        current_file: Currently processing file
        current_progress: Progress of current file (0-100)
    """
    return rx.vstack(
        rx.heading("Batch Import Progress", size="4"),
        
        # Overall progress
        rx.vstack(
            rx.text(
                f"Files: {completed_files} / {total_files}",
                size="2",
                weight="bold",
            ),
            rx.progress(
                value=completed_files,
                max=total_files,
                width="100%",
                height="10px",
            ),
            spacing="2",
            width="100%",
        ),
        
        rx.divider(),
        
        # Current file progress
        rx.vstack(
            rx.hstack(
                rx.spinner(size="2"),
                rx.text(f"Processing: {current_file}", size="2"),
                spacing="2",
            ),
            rx.progress(
                value=current_progress,
                max=100,
                width="100%",
                height="6px",
            ),
            spacing="2",
            width="100%",
        ),
        
        spacing="3",
        width="100%",
    )


def import_log_viewer(
    log_messages: rx.Var[list],
) -> rx.Component:
    """
    Viewer for import log messages.
    
    Args:
        log_messages: List of log message dictionaries
    """
    return rx.vstack(
        rx.heading("Import Log", size="4"),
        
        rx.box(
            rx.foreach(
                log_messages,
                lambda msg: rx.hstack(
                    rx.text(
                        msg["timestamp"],
                        size="1",
                        color=rx.color("gray", 10),
                    ),
                    rx.text(
                        msg["message"],
                        size="2",
                    ),
                    spacing="2",
                ),
            ),
            max_height="300px",
            overflow_y="auto",
            width="100%",
            padding="2",
            bg=rx.color("gray", 2),
            border_radius="md",
        ),
        
        spacing="2",
        width="100%",
    )
