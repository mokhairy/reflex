"""
Data state management for viewing and querying data.
"""

import reflex as rx
from datetime import date, datetime, timedelta
from typing import Optional, List, Dict
import pandas as pd


class DataState(rx.State):
    """State for managing data viewing and queries"""
    
    # Current view
    current_view: str = "Dashboard"
    current_data_type: str = "vp"  # vp, node, vaps, sps
    
    # Date selection
    production_date: date = datetime.now().date()
    production_date_str: str = datetime.now().strftime("%Y-%m-%d")
    available_dates: List[str] = []
    
    # Data loading
    is_loading: bool = False
    load_status: str = "Ready"
    
    # Data storage
    vp_data: List[Dict] = []
    node_data: List[Dict] = []
    vaps_data: List[Dict] = []
    
    # Statistics
    vp_total: int = 0
    vp_pass: int = 0
    vp_fail: int = 0
    vp_pass_rate: float = 0.0
    vp_avg_force: float = 0.0
    vp_avg_phase: float = 0.0
    
    node_total: int = 0
    node_pass: int = 0
    node_fail: int = 0
    node_pass_rate: float = 0.0
    node_avg_tilt: float = 0.0
    node_avg_frequency: float = 0.0
    node_avg_resistance: float = 0.0
    
    # Filters
    qc_filter: str = "All"  # All, Pass Only, Fail Only, Unknown Only
    
    # Pagination
    current_page: int = 1
    page_size: int = 25
    total_pages: int = 1
    
    def set_view(self, view: str):
        """Set current view"""
        self.current_view = view
    
    def set_data_type(self, data_type: str):
        """Set current data type"""
        self.current_data_type = data_type
    
    def set_production_date(self, date_str: str):
        """Set production date and load data"""
        self.production_date_str = date_str
        try:
            self.production_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            self.load_data_for_date()
        except ValueError:
            pass
    
    def prev_date(self):
        """Go to previous date"""
        self.production_date = self.production_date - timedelta(days=1)
        self.production_date_str = self.production_date.strftime("%Y-%m-%d")
        self.load_data_for_date()
    
    def next_date(self):
        """Go to next date"""
        self.production_date = self.production_date + timedelta(days=1)
        self.production_date_str = self.production_date.strftime("%Y-%m-%d")
        self.load_data_for_date()
    
    def load_data_for_date(self):
        """Load data for currently selected date"""
        self.is_loading = True
        self.load_status = f"Loading data for {self.production_date_str}..."
        
        try:
            from ..database.session import get_session
            from ..database.service import DatabaseService
            
            session = get_session("data/seismic_qc.db")
            service = DatabaseService(session)
            
            # Load VP data
            vp_df = service.get_vp_data_by_date(self.production_date)
            if not vp_df.empty:
                self.vp_data = vp_df.to_dict('records')
                self.vp_total = len(vp_df)
                
                # Calculate stats
                stats = service.get_vp_statistics_by_date(self.production_date)
                self.vp_avg_force = stats.get('avg_force', 0.0)
                self.vp_avg_phase = stats.get('avg_phase', 0.0)
                
                # QC summary
                qc_summary = service.get_qc_summary(self.production_date, 'vp')
                self.vp_pass = qc_summary.get('pass', 0)
                self.vp_fail = qc_summary.get('fail', 0)
                self.vp_pass_rate = qc_summary.get('pass_rate', 0.0)
            else:
                self.vp_data = []
                self.vp_total = 0
                self.vp_pass = 0
                self.vp_fail = 0
                self.vp_pass_rate = 0.0
            
            # Load Node data
            node_df = service.get_node_data_by_date(self.production_date)
            if not node_df.empty:
                self.node_data = node_df.to_dict('records')
                self.node_total = len(node_df)
                
                # Calculate stats
                stats = service.get_node_statistics_by_date(self.production_date)
                self.node_avg_tilt = stats.get('avg_tilt', 0.0)
                self.node_avg_frequency = stats.get('avg_frequency', 0.0)
                self.node_avg_resistance = stats.get('avg_resistance', 0.0)
                
                # QC summary
                qc_summary = service.get_qc_summary(self.production_date, 'node')
                self.node_pass = qc_summary.get('pass', 0)
                self.node_fail = qc_summary.get('fail', 0)
                self.node_pass_rate = qc_summary.get('pass_rate', 0.0)
            else:
                self.node_data = []
                self.node_total = 0
                self.node_pass = 0
                self.node_fail = 0
                self.node_pass_rate = 0.0
            
            session.close()
            
            self.load_status = f"✓ Loaded {self.vp_total} VP, {self.node_total} Node records"
            
        except Exception as e:
            self.load_status = f"❌ Error: {str(e)}"
            self.vp_data = []
            self.node_data = []
        
        finally:
            self.is_loading = False
    
    def set_qc_filter(self, filter_value: str):
        """Set QC status filter"""
        self.qc_filter = filter_value
    
    def prev_page(self):
        """Go to previous page"""
        if self.current_page > 1:
            self.current_page -= 1
    
    def next_page(self):
        """Go to next page"""
        if self.current_page < self.total_pages:
            self.current_page += 1
    
    def refresh_data(self):
        """Refresh current data"""
        self.load_data_for_date()
