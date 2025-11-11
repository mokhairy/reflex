"""
Data table component with sorting, filtering, and pagination.
"""

import reflex as rx
from typing import List, Dict, Any


def data_table(
    data: rx.Var[List[Dict[str, Any]]],
    columns: List[str],
    page_size: int = 25,
) -> rx.Component:
    """
    Paginated data table with sorting.
    
    Args:
        data: List of data dictionaries
        columns: Column names to display
        page_size: Number of rows per page
    """
    return rx.vstack(
        rx.table.root(
            rx.table.header(
                rx.table.row(
                    *[
                        rx.table.column_header_cell(
                            col.replace('_', ' ').title()
                        )
                        for col in columns
                    ]
                ),
            ),
            rx.table.body(
                rx.foreach(
                    data,
                    lambda row: rx.table.row(
                        *[
                            rx.table.cell(row[col])
                            for col in columns
                        ]
                    ),
                ),
            ),
            width="100%",
            variant="surface",
        ),
        
        width="100%",
        spacing="3",
    )


def vp_data_table(
    vp_records: rx.Var[List[Dict]],
) -> rx.Component:
    """
    Specialized table for VP records.
    
    Args:
        vp_records: List of VP record dictionaries
    """
    return rx.vstack(
        rx.heading("VP Records", size="4"),
        
        rx.table.root(
            rx.table.header(
                rx.table.row(
                    rx.table.column_header_cell("VP #"),
                    rx.table.column_header_cell("Easting"),
                    rx.table.column_header_cell("Northing"),
                    rx.table.column_header_cell("Peak Force"),
                    rx.table.column_header_cell("Avg Phase"),
                    rx.table.column_header_cell("QC Status"),
                ),
            ),
            rx.table.body(
                rx.foreach(
                    vp_records,
                    lambda rec: rx.table.row(
                        rx.table.cell(rec["vp_number"]),
                        rx.table.cell(f"{rec['easting']:.2f}"),
                        rx.table.cell(f"{rec['northing']:.2f}"),
                        rx.table.cell(f"{rec['peak_force']:.1f}"),
                        rx.table.cell(f"{rec['avg_phase']:.2f}"),
                        rx.table.cell(
                            rx.badge(
                                rec["qc_status"],
                                color_scheme=rx.cond(
                                    rec["qc_status"] == "PASS",
                                    "green",
                                    rx.cond(
                                        rec["qc_status"] == "FAIL",
                                        "red",
                                        "gray"
                                    )
                                ),
                            )
                        ),
                    ),
                ),
            ),
            width="100%",
            variant="surface",
        ),
        
        width="100%",
        spacing="3",
    )


def node_data_table(
    node_records: rx.Var[List[Dict]],
) -> rx.Component:
    """
    Specialized table for Node records.
    
    Args:
        node_records: List of Node record dictionaries
    """
    return rx.vstack(
        rx.heading("Node Records", size="4"),
        
        rx.table.root(
            rx.table.header(
                rx.table.row(
                    rx.table.column_header_cell("Node ID"),
                    rx.table.column_header_cell("Easting"),
                    rx.table.column_header_cell("Northing"),
                    rx.table.column_header_cell("Tilt"),
                    rx.table.column_header_cell("Frequency"),
                    rx.table.column_header_cell("Resistance"),
                    rx.table.column_header_cell("QC Status"),
                ),
            ),
            rx.table.body(
                rx.foreach(
                    node_records,
                    lambda rec: rx.table.row(
                        rx.table.cell(rec["node_id"]),
                        rx.table.cell(f"{rec['easting']:.2f}"),
                        rx.table.cell(f"{rec['northing']:.2f}"),
                        rx.table.cell(f"{rec['tilt']:.1f}"),
                        rx.table.cell(f"{rec['frequency']:.2f}"),
                        rx.table.cell(f"{rec['resistance']:.1f}"),
                        rx.table.cell(
                            rx.badge(
                                rec["qc_status"],
                                color_scheme=rx.cond(
                                    rec["qc_status"] == "PASS",
                                    "green",
                                    rx.cond(
                                        rec["qc_status"] == "FAIL",
                                        "red",
                                        "gray"
                                    )
                                ),
                            )
                        ),
                    ),
                ),
            ),
            width="100%",
            variant="surface",
        ),
        
        width="100%",
        spacing="3",
    )


def table_pagination(
    current_page: rx.Var[int],
    total_pages: rx.Var[int],
    on_prev: callable,
    on_next: callable,
) -> rx.Component:
    """
    Pagination controls for data table.
    
    Args:
        current_page: Current page number
        total_pages: Total number of pages
        on_prev: Callback for previous page
        on_next: Callback for next page
    """
    return rx.hstack(
        rx.button(
            rx.icon("chevron_left"),
            "Previous",
            on_click=on_prev,
            disabled=current_page <= 1,
            variant="soft",
            size="2",
        ),
        
        rx.text(
            f"Page {current_page} of {total_pages}",
            size="2",
        ),
        
        rx.button(
            "Next",
            rx.icon("chevron_right"),
            on_click=on_next,
            disabled=current_page >= total_pages,
            variant="soft",
            size="2",
        ),
        
        spacing="3",
        align="center",
    )
