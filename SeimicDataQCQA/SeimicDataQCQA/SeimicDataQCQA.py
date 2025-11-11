"""
Main Reflex application for Seismic Data QC/QA.
Migrated from SeismicQcTools_Pro (PyQt6) to web app.

Author: Mohamed Khairy
Email: mkhairy@londontrade.ca
Date: November 11, 2025
"""

import reflex as rx
from datetime import datetime, date

# Import state managers
from .state import ImportState, DataState

# Import UI components
from .components import (
    enhanced_date_picker,
    file_upload_component,
    vp_data_table,
    node_data_table,
    qc_summary_card,
    vp_statistics_panel,
    node_statistics_panel,
    import_progress_bar,
    import_result_card,
    toolbar
)

from rxconfig import config


class MainState(rx.State):
    """Main application state"""
    
    # Database & Config
    database_path: str = "data/seismic_qc.db"
    current_project: str = "25BB"
    
    # Date Selection
    production_date: date = datetime.now().date()
    current_date_str: str = datetime.now().strftime("%Y-%m-%d")
    available_dates: list[str] = []
    
    # UI State
    is_loading: bool = False
    status_message: str = "Ready - Select a date to load data"
    progress: int = 0
    
    # Data counts
    vp_data_count: int = 0
    node_data_count: int = 0
    database_initialized: bool = False
    
    def on_mount(self):
        """Called when page loads"""
        self.check_database()
    
    def check_database(self):
        """Check if database exists"""
        from pathlib import Path
        db_path = Path(self.database_path)
        self.database_initialized = db_path.exists()
        if not self.database_initialized:
            self.status_message = "⚠️ Database not initialized. Run: python -m SeimicDataQCQA.database.init_db"
        else:
            self.status_message = "✓ Database ready - Select a date to view data"
            # Load available dates
            self.load_available_dates()
    
    def load_available_dates(self):
        """Load list of available dates from database"""
        try:
            from .database.session import get_session
            from .database.service import DatabaseService
            
            session = get_session(self.database_path)
            service = DatabaseService(session)
            
            # Get available dates for VP data
            dates = service.get_available_dates("vp")
            self.available_dates = [d.strftime("%Y-%m-%d") for d in dates]
            
            session.close()
        except Exception as e:
            self.status_message = f"Error loading dates: {str(e)}"
    
    def set_production_date(self, new_date: str):
        """Update production date"""
        self.current_date_str = new_date
        try:
            self.production_date = datetime.strptime(new_date, "%Y-%m-%d").date()
            self.status_message = f"Loading data for {new_date}..."
            self.load_data()
        except Exception as e:
            self.status_message = f"Invalid date format: {str(e)}"
    
    def load_data(self):
        """Load data for selected date"""
        self.is_loading = True
        self.progress = 10
        
        try:
            from .database.session import get_session
            from .database.service import DatabaseService
            
            self.progress = 30
            session = get_session(self.database_path)
            service = DatabaseService(session)
            
            # Load VP data
            self.progress = 50
            vp_df = service.get_vp_data_by_date(self.production_date)
            self.vp_data_count = len(vp_df) if not vp_df.empty else 0
            
            # Load Node data
            self.progress = 70
            node_df = service.get_node_data_by_date(self.production_date)
            self.node_data_count = len(node_df) if not node_df.empty else 0
            
            session.close()
            
            self.progress = 100
            self.status_message = f"✓ Loaded {self.vp_data_count} VP records, {self.node_data_count} Node records"
            
        except Exception as e:
            self.status_message = f"Error loading data: {str(e)}"
        finally:
            self.is_loading = False
    
    def initialize_database(self):
        """Initialize the database"""
        self.run_init_db()
    
    def run_init_db(self):
        """Run database initialization"""
        self.is_loading = True
        self.status_message = "Initializing database..."
        
        try:
            from .database.init_db import init_database
            init_database(self.database_path)
            self.database_initialized = True
            self.status_message = "✓ Database initialized successfully!"
        except Exception as e:
            self.status_message = f"Error initializing database: {str(e)}"
        finally:
            self.is_loading = False


def navbar() -> rx.Component:
    """Top navigation bar"""
    return rx.hstack(
        rx.heading("SeismicDataQCQA", size="7", color=rx.color("accent", 11)),
        rx.spacer(),
        rx.hstack(
            rx.badge(
                "Project: 25BB",
                variant="soft",
                size="2",
            ),
            rx.icon_button(
                rx.icon("moon"),
                on_click=rx.toggle_color_mode,
                variant="ghost",
                size="2",
            ),
            spacing="4",
        ),
        width="100%",
        padding="4",
        bg=rx.color("accent", 3),
        border_radius="lg",
    )


def dashboard_view() -> rx.Component:
    """Dashboard view with statistics"""
    return rx.vstack(
        rx.heading("Dashboard", size="6"),
        
        # Date selector
        enhanced_date_picker(
            DataState.production_date_str,
            DataState.available_dates,
            DataState.set_production_date
        ),
        
        # Statistics panels
        rx.grid(
            vp_statistics_panel(
                DataState.vp_total,
                DataState.vp_avg_force,
                DataState.vp_avg_phase,
                DataState.vp_pass,
                DataState.vp_fail
            ),
            node_statistics_panel(
                DataState.node_total,
                DataState.node_avg_tilt,
                DataState.node_avg_frequency,
                DataState.node_avg_resistance,
                DataState.node_pass,
                DataState.node_fail
            ),
            columns="2",
            gap="4",
            width="100%",
        ),
        
        # QC Summary
        rx.grid(
            qc_summary_card(
                DataState.vp_total,
                DataState.vp_pass,
                DataState.vp_fail,
                0,
                DataState.vp_pass_rate
            ),
            qc_summary_card(
                DataState.node_total,
                DataState.node_pass,
                DataState.node_fail,
                0,
                DataState.node_pass_rate
            ),
            columns="2",
            gap="4",
            width="100%",
        ),
        
        spacing="4",
        width="100%",
    )


def data_view() -> rx.Component:
    """Data table view"""
    return rx.vstack(
        rx.heading("Data Browser", size="6"),
        
        # Date and filters
        rx.hstack(
            enhanced_date_picker(
                DataState.production_date_str,
                DataState.available_dates,
                DataState.set_production_date
            ),
            rx.select(
                ["All", "Pass Only", "Fail Only", "Unknown Only"],
                value=DataState.qc_filter,
                on_change=DataState.set_qc_filter,
                placeholder="QC Filter",
            ),
            spacing="4",
            width="100%",
        ),
        
        # Data type tabs
        rx.tabs.root(
            rx.tabs.list(
                rx.tabs.trigger("VP Data", value="vp"),
                rx.tabs.trigger("Node Data", value="node"),
            ),
            
            rx.tabs.content(
                vp_data_table(DataState.vp_data),
                value="vp",
            ),
            
            rx.tabs.content(
                node_data_table(DataState.node_data),
                value="node",
            ),
            
            value=DataState.current_data_type,
            on_change=DataState.set_data_type,
        ),
        
        spacing="4",
        width="100%",
    )


def import_view() -> rx.Component:
    """File import view"""
    return rx.vstack(
        rx.heading("Import Data", size="6"),
        
        # Configuration section
        rx.card(
            rx.vstack(
                rx.heading("Import Settings", size="4"),
                
                # File type selector
                rx.vstack(
                    rx.text("File Type:", size="2", weight="bold"),
                    rx.select(
                        ["VP", "VAPS", "Node Quantum", "SPS"],
                        value=ImportState.selected_file_type,
                        on_change=ImportState.set_file_type,
                        placeholder="Select file type",
                        size="3",
                    ),
                    spacing="2",
                    width="100%",
                ),
                
                # Production date
                rx.vstack(
                    rx.text("Production Date:", size="2", weight="bold"),
                    rx.input(
                        type="date",
                        value=ImportState.production_date_str,
                        on_change=ImportState.set_production_date,
                        size="3",
                    ),
                    spacing="2",
                    width="100%",
                ),
                
                # Project name
                rx.vstack(
                    rx.text("Project Name:", size="2", weight="bold"),
                    rx.input(
                        value=ImportState.project_name,
                        on_change=ImportState.set_project_name,
                        placeholder="e.g., 25BB",
                        size="3",
                    ),
                    spacing="2",
                    width="100%",
                ),
                
                spacing="4",
                width="100%",
            ),
        ),
        
        # File upload
        rx.card(
            rx.vstack(
                rx.heading("Upload File", size="4"),
                
                rx.upload(
                    rx.vstack(
                        rx.button(
                            rx.hstack(
                                rx.icon("upload"),
                                rx.text("Select File"),
                                spacing="2",
                            ),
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
                    id="seismic_file_upload",
                    multiple=False,
                    accept={
                        ".csv": [],
                        ".txt": [],
                        ".dat": [],
                        ".sps": [],
                    },
                    max_files=1,
                    max_size=100 * 1024 * 1024,  # 100 MB
                    border=f"2px dashed {rx.color('gray', 7)}",
                    padding="2em",
                    border_radius="lg",
                    on_drop=ImportState.handle_upload(rx.upload_files(upload_id="seismic_file_upload")),
                ),
                
                # Selected file display
                rx.cond(
                    rx.selected_files("seismic_file_upload"),
                    rx.vstack(
                        rx.text("Selected file:", size="2", weight="bold"),
                        rx.foreach(
                            rx.selected_files("seismic_file_upload"),
                            lambda file: rx.hstack(
                                rx.icon("file_text", size=16, color=rx.color("blue", 11)),
                                rx.text(file, size="2"),
                                spacing="2",
                            ),
                        ),
                        spacing="2",
                        width="100%",
                    ),
                ),
                
                # Upload button
                rx.text(
                    "Files will be processed automatically on drop or after selection",
                    size="2",
                    color=rx.color("gray", 11),
                ),
                
                # Format info
                rx.callout(
                    rx.vstack(
                        rx.text("Supported formats:", weight="bold", size="2"),
                        rx.text("• VP: CSV or fixed-width text", size="1"),
                        rx.text("• VAPS: CSV format", size="1"),
                        rx.text("• Node Quantum: CSV format", size="1"),
                        rx.text("• SPS: Standard SPS format (.sps)", size="1"),
                        spacing="1",
                    ),
                    icon="info",
                    size="1",
                ),
                
                spacing="4",
                width="100%",
            ),
        ),
        
        # Import progress
        rx.cond(
            ImportState.is_importing,
            import_progress_bar(
                ImportState.import_progress,
                ImportState.import_status,
                ImportState.is_importing
            ),
        ),
        
        # Import log
        rx.cond(
            ImportState.import_log.length() > 0,
            rx.card(
                rx.vstack(
                    rx.hstack(
                        rx.heading("Import Log", size="4"),
                        rx.spacer(),
                        rx.button(
                            "Clear Log",
                            on_click=ImportState.clear_log,
                            variant="soft",
                            size="2",
                        ),
                        width="100%",
                    ),
                    
                    rx.box(
                        rx.foreach(
                            ImportState.import_log,
                            lambda record: rx.hstack(
                                rx.text(
                                    record["timestamp"],
                                    size="1",
                                    color=rx.color("gray", 11),
                                    width="80px",
                                ),
                                rx.text(record["message"], size="2"),
                                spacing="3",
                                padding="2",
                                border_bottom=f"1px solid {rx.color('gray', 5)}",
                            ),
                        ),
                        max_height="300px",
                        overflow="auto",
                        width="100%",
                    ),
                    
                    spacing="3",
                    width="100%",
                ),
            ),
        ),
        
        spacing="4",
        width="100%",
    )


def plots_view() -> rx.Component:
    """Plots view (Phase 4 - coming soon)"""
    return rx.vstack(
        rx.heading("Plots & Visualization", size="6"),
        
        rx.center(
            rx.vstack(
                rx.icon("bar-chart-3", size=64, color=rx.color("gray", 8)),
                rx.text(
                    "Plotting System - Phase 4",
                    size="5",
                    weight="bold",
                    color=rx.color("gray", 11),
                ),
                rx.text(
                    "12 interactive plot types coming soon:",
                    size="3",
                    color=rx.color("gray", 10),
                ),
                rx.text("• VP Attributes (6 subplots)", size="2"),
                rx.text("• VP Histograms", size="2"),
                rx.text("• VP Activity Timeline", size="2"),
                rx.text("• Node Attributes (6 subplots)", size="2"),
                rx.text("• Node Histograms", size="2"),
                rx.text("• Node Distribution Maps", size="2"),
                spacing="3",
            ),
            height="500px",
        ),
        
        spacing="4",
        width="100%",
    )


def index() -> rx.Component:
    """Main application page"""
    return rx.container(
        rx.vstack(
            navbar(),
            
            # Main content area with tabs
            rx.tabs.root(
                rx.tabs.list(
                    rx.tabs.trigger(
                        rx.hstack(
                            rx.icon("layout-dashboard"),
                            rx.text("Dashboard"),
                            spacing="2",
                        ),
                        value="dashboard",
                    ),
                    rx.tabs.trigger(
                        rx.hstack(
                            rx.icon("table"),
                            rx.text("Data"),
                            spacing="2",
                        ),
                        value="data",
                    ),
                    rx.tabs.trigger(
                        rx.hstack(
                            rx.icon("upload"),
                            rx.text("Import"),
                            spacing="2",
                        ),
                        value="import",
                    ),
                    rx.tabs.trigger(
                        rx.hstack(
                            rx.icon("bar-chart-3"),
                            rx.text("Plots"),
                            spacing="2",
                        ),
                        value="plots",
                    ),
                ),
                
                rx.tabs.content(
                    dashboard_view(),
                    value="dashboard",
                ),
                
                rx.tabs.content(
                    data_view(),
                    value="data",
                ),
                
                rx.tabs.content(
                    import_view(),
                    value="import",
                ),
                
                rx.tabs.content(
                    plots_view(),
                    value="plots",
                ),
                
                value=DataState.current_view.lower(),
                on_change=lambda v: DataState.set_view(v.capitalize()),
                variant="soft",
            ),
            
            # Status bar
            rx.box(
                rx.hstack(
                    rx.icon("info", size=16),
                    rx.text(DataState.load_status, size="2"),
                    rx.spacer(),
                    rx.cond(
                        DataState.is_loading,
                        rx.spinner(size="1"),
                    ),
                    spacing="2",
                    width="100%",
                ),
                padding="3",
                bg=rx.color("gray", 3),
                border_radius="lg",
            ),
            
            spacing="4",
            width="100%",
            padding="4",
        ),
        size="4",
        on_mount=DataState.load_data_for_date,
    )


app = rx.App()
app.add_page(index)

