# SeismicQcTools_Pro to SeismicDataQCQA Migration Plan
**From: PyQt6 Desktop App → To: Reflex Web App**

**Date:** November 11, 2025  
**Version:** 1.0  
**Target:** Complete feature parity with web accessibility

---

## Executive Summary

This document outlines the complete migration strategy from **SeismicQcTools_Pro** (v2.6.1 - PyQt6 desktop application) to **SeismicDataQCQA** (Reflex web application). The migration will preserve all features while leveraging web technologies for improved accessibility, deployment, and collaboration.

### Migration Benefits
- ✅ **Multi-user Access**: Web-based for team collaboration
- ✅ **Cross-platform**: No desktop installation required
- ✅ **Real-time Updates**: Live data synchronization
- ✅ **Cloud Deployment**: Accessible anywhere
- ✅ **Simpler Distribution**: Single URL vs. executable deployment
- ✅ **Pure Python**: Maintain 100% Python codebase (no JavaScript)

---

## Table of Contents

1. [Current State Analysis](#1-current-state-analysis)
2. [Technology Stack Mapping](#2-technology-stack-mapping)
3. [Database Architecture](#3-database-architecture)
4. [Feature Migration Map](#4-feature-migration-map)
5. [Implementation Phases](#5-implementation-phases)
6. [Detailed Component Migration](#6-detailed-component-migration)
7. [File Structure](#7-file-structure)
8. [Testing Strategy](#8-testing-strategy)
9. [Deployment Plan](#9-deployment-plan)
10. [Risk Mitigation](#10-risk-mitigation)

---

## 1. Current State Analysis

### 1.1 SeismicQcTools_Pro Features Inventory

#### Core Features
- **VP (Vibrator Point) Analysis**
  - Attribute plots (Phase, Distortion, Force)
  - Histogram/density visualizations
  - Fleet-specific analysis
  - QC threshold validation
  
- **VP Activity Analysis**
  - Daily production tracking
  - Fleet performance metrics
  - Timeline visualizations
  
- **Node Quantum Analysis**
  - BITS report processing
  - Sensor quality metrics (Frequency, Damping, Sensitivity, THD, Noise, Tilt)
  - Quantum test results
  
- **VAPS Data Processing**
  - Vibrator acquisition parameters
  - Performance correlation analysis
  
- **SPS Integration**
  - Survey point system data
  - Spatial geometry management
  
#### UI Components
1. **Main Window**
   - Date picker
   - Database selector
   - Plot navigation (Prev/Next)
   - Plot type selector (6 types)
   - Save plot functionality
   - Theme toggle (Dark/Light)
   - Keyboard shortcuts

2. **Database CRUD Manager**
   - Create/Read/Update/Delete operations
   - Table browsing
   - Query execution
   - Import/Export functionality

3. **Configuration Manager**
   - Project settings editor
   - Threshold management
   - File path configuration

4. **QC Statistics Panel**
   - Real-time statistics
   - Pass/Fail counts
   - Performance metrics

5. **Plot Panel**
   - Matplotlib integration
   - Interactive navigation
   - Export capabilities
   - Zoom/Pan tools

#### Database Schema
```sql
-- VP/VAPS Tables
- vp_files (metadata)
- vp_records (performance data)
- vaps_files (metadata)
- vaps_records (detailed parameters)

-- Node Tables
- rcvr_points (spatial geometry - EPSG:3440)
- node_quantum_files (metadata)
- node_quantum_attributes (QC metrics)

-- SPS Tables
- sps_files (metadata)
- sps_records (survey points)
```

#### Technical Stack
- **GUI**: PyQt6
- **Plotting**: Matplotlib (QtAgg backend)
- **Database**: SQLite + SpatiaLite
- **Data**: Pandas, NumPy, SciPy
- **Geospatial**: GeoPandas, Shapely, Fiona
- **Themes**: Catppuccin colors
- **Fonts**: Roboto (platform-optimized)

---

## 2. Technology Stack Mapping

### 2.1 Framework Conversion

| PyQt6 Desktop | Reflex Web | Purpose |
|---------------|------------|---------|
| `QMainWindow` | `rx.Component` | Main application container |
| `QWidget` | `rx.box`, `rx.container` | Layout containers |
| `QVBoxLayout` | `rx.vstack` | Vertical layout |
| `QHBoxLayout` | `rx.hstack` | Horizontal layout |
| `QPushButton` | `rx.button` | Interactive buttons |
| `QLabel` | `rx.text`, `rx.heading` | Text display |
| `QDateEdit` | `rx.date_picker` | Date selection |
| `QComboBox` | `rx.select` | Dropdown selection |
| `QLineEdit` | `rx.input` | Text input |
| `QTableWidget` | `rx.data_table` | Tabular data |
| `QProgressBar` | `rx.progress` | Progress indicator |
| `QSplitter` | `rx.grid` with responsive cols | Resizable panels |
| `QThread` | `rx.background` task | Async operations |
| `pyqtSignal` | `rx.event` handlers | Event system |
| `QMessageBox` | `rx.alert_dialog` | Dialogs/alerts |
| `QFileDialog` | `rx.upload`, download | File operations |

### 2.2 Plotting Strategy

| Current (Desktop) | Reflex Web | Implementation |
|-------------------|------------|----------------|
| Matplotlib (QtAgg) | Plotly | Interactive web plots |
| FigureCanvas | `rx.plotly` component | Plot rendering |
| NavigationToolbar | Plotly built-in tools | Zoom/Pan/Export |
| `plt.savefig()` | Plotly export | Image download |

**Alternative**: Keep Matplotlib and serve as base64 images via `rx.image`

### 2.3 Database Layer

| Current | Reflex | Notes |
|---------|--------|-------|
| SQLite + SpatiaLite | SQLite + SQLAlchemy | Keep SQLite for compatibility |
| Direct SQL queries | SQLAlchemy ORM | Type-safe queries |
| `pandas.read_sql` | Same | Pandas works with Reflex |
| Spatial queries | GeoAlchemy2 | Spatial extension support |

---

## 3. Database Architecture

### 3.1 SQLAlchemy Models

Create ORM models to replace direct SQL:

```python
# database/models.py
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from geoalchemy2 import Geometry

Base = declarative_base()

class VpFile(Base):
    __tablename__ = 'vp_files'
    id = Column(Integer, primary_key=True)
    filename = Column(String)
    upload_date = Column(DateTime)
    # ... other fields

class VpRecord(Base):
    __tablename__ = 'vp_records'
    id = Column(Integer, primary_key=True)
    file_id = Column(Integer, ForeignKey('vp_files.id', ondelete='CASCADE'))
    line = Column(String)
    vibrator = Column(String)
    station = Column(String)
    time_break = Column(DateTime)
    avg_phase = Column(Float)
    peak_phase = Column(Float)
    avg_dist = Column(Float)
    peak_dist = Column(Float)
    avg_force = Column(Float)
    peak_force = Column(Float)
    easting = Column(Float)
    northing = Column(Float)
    elevation = Column(Float)
    # ... other fields

class VapsFile(Base):
    __tablename__ = 'vaps_files'
    # Similar structure

class VapsRecord(Base):
    __tablename__ = 'vaps_records'
    # Detailed VAPS parameters

class RcvrPoint(Base):
    __tablename__ = 'rcvr_points'
    id = Column(Integer, primary_key=True)
    point_id = Column(String)
    geometry = Column(Geometry('POINT', srid=3440))  # EPSG:3440
    # ... other fields

class NodeQuantumFile(Base):
    __tablename__ = 'node_quantum_files'
    # Metadata

class NodeQuantumAttribute(Base):
    __tablename__ = 'node_quantum_attributes'
    id = Column(Integer, primary_key=True)
    qtm_sn = Column(String)
    test_time = Column(DateTime)
    bits_type = Column(String)
    frequency = Column(Float)
    damping = Column(Float)
    sensitivity = Column(Float)
    resistance = Column(Float)
    thd = Column(Float)
    noise = Column(Float)
    tilt = Column(Float)
    # ... other fields

class SpsFile(Base):
    __tablename__ = 'sps_files'
    # Metadata

class SpsRecord(Base):
    __tablename__ = 'sps_records'
    # Survey points
```

### 3.2 Database Service Layer

```python
# database/service.py
from typing import List, Optional
from datetime import date
import pandas as pd
from sqlalchemy.orm import Session
from .models import VpRecord, NodeQuantumAttribute

class DatabaseService:
    """Service layer for database operations"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def get_vp_data_by_date(self, production_date: date) -> pd.DataFrame:
        """Get VP records for a specific date"""
        query = self.session.query(VpRecord).filter(
            VpRecord.time_break >= f"{production_date} 00:00:00",
            VpRecord.time_break <= f"{production_date} 23:59:59"
        )
        return pd.read_sql(query.statement, self.session.bind)
    
    def get_node_data_by_date(self, production_date: date) -> pd.DataFrame:
        """Get Node records for a specific date"""
        query = self.session.query(NodeQuantumAttribute).filter(
            NodeQuantumAttribute.test_time >= f"{production_date} 00:00:00",
            NodeQuantumAttribute.test_time <= f"{production_date} 23:59:59"
        )
        return pd.read_sql(query.statement, self.session.bind)
    
    def create_vp_record(self, data: dict) -> VpRecord:
        """Create new VP record"""
        record = VpRecord(**data)
        self.session.add(record)
        self.session.commit()
        return record
    
    def update_vp_record(self, id: int, data: dict) -> Optional[VpRecord]:
        """Update existing VP record"""
        record = self.session.query(VpRecord).filter_by(id=id).first()
        if record:
            for key, value in data.items():
                setattr(record, key, value)
            self.session.commit()
        return record
    
    def delete_vp_record(self, id: int) -> bool:
        """Delete VP record"""
        record = self.session.query(VpRecord).filter_by(id=id).first()
        if record:
            self.session.delete(record)
            self.session.commit()
            return True
        return False
    
    # Similar methods for Node, VAPS, SPS data...
```

---

## 4. Feature Migration Map

### 4.1 Core Features Mapping

| Feature | Current Implementation | Reflex Implementation | Priority |
|---------|----------------------|----------------------|----------|
| **Date Selection** | QDateEdit | `rx.date_picker` | P0 - Critical |
| **Database Selection** | QComboBox + file dialog | `rx.select` + file upload | P0 - Critical |
| **Plot Generation** | Matplotlib in QThread | Plotly + `rx.background` | P0 - Critical |
| **Plot Navigation** | Prev/Next buttons | `rx.button` with state | P0 - Critical |
| **Plot Types** | 6 radio buttons | `rx.radio_group` | P0 - Critical |
| **Statistics Display** | QLabel updates | `rx.stat` components | P1 - High |
| **Theme Toggle** | Custom theme manager | `rx.color_mode` | P1 - High |
| **Database CRUD** | Custom dialog + table widget | Modal + `rx.data_table` | P1 - High |
| **Configuration Editor** | Dialog + form widgets | Modal + `rx.form` | P2 - Medium |
| **Export Plots** | Save file dialog | Download link | P1 - High |
| **Import Data** | File dialog + parsing | Upload + processing | P1 - High |
| **Keyboard Shortcuts** | Qt key events | Browser hotkeys (limited) | P3 - Low |

### 4.2 Plot Types to Migrate

1. **VP Attributes** (6 subplots)
   - Average Phase vs Station
   - Average Distortion vs Station
   - Average Force vs Station
   - Peak Phase vs Station
   - Peak Distortion vs Station
   - Peak Force vs Station

2. **VP Attributes Histogram** (6 density plots)
   - Density distributions for each attribute

3. **VP Activity** (Timeline visualization)
   - Production timeline
   - Fleet activity
   - Downtime analysis

4. **VP Activity Errors** (Error analysis)
   - Error categorization
   - Failure patterns

5. **Node Attributes** (6 subplots)
   - Frequency, Damping, Sensitivity
   - Resistance, THD, Noise
   - Tilt analysis

6. **Node Histogram** (6 density plots)
   - Density distributions for sensor metrics

---

## 5. Implementation Phases

### **Phase 1: Foundation (Weeks 1-2)**
**Goal**: Set up project structure and core infrastructure

#### Tasks:
1. ✅ Initialize Reflex project (already done)
2. Configure SQLAlchemy + GeoAlchemy2
3. Create database models from existing schema
4. Implement database service layer
5. Set up configuration management
6. Create base layout and navigation

**Deliverables**:
- Working database connection
- All ORM models defined
- Basic app layout with routing
- Configuration loader

---

### **Phase 2: Data Layer (Weeks 3-4)**
**Goal**: Complete database operations and data fetching

#### Tasks:
1. Implement CRUD operations for all tables
2. Create data import functionality (VP, VAPS, Node, SPS)
3. Date-based query functions
4. Statistics calculation functions
5. Database initialization scripts
6. Data validation and error handling

**Deliverables**:
- Full CRUD functionality
- Data import working
- Query service complete
- Unit tests for data layer

---

### **Phase 3: Core UI (Weeks 5-6)**
**Goal**: Build main user interface components

#### Tasks:
1. Create main dashboard layout
2. Implement date picker with validation
3. Database selector component
4. Plot type selector (radio group)
5. Navigation controls (Prev/Next)
6. Loading states and progress indicators
7. Error handling and user feedback

**Deliverables**:
- Functional main UI
- State management working
- Navigation functional
- User feedback system

---

### **Phase 4: Plotting System (Weeks 7-9)**
**Goal**: Migrate all plot types to Plotly

#### Tasks:
1. Convert VP Attributes plots to Plotly
2. Convert VP Histograms to Plotly
3. Convert VP Activity plots to Plotly
4. Convert Node Attributes plots to Plotly
5. Convert Node Histograms to Plotly
6. Implement Catppuccin theme for plots
7. Add plot export functionality
8. Optimize plot rendering performance

**Deliverables**:
- All 6 plot types working
- Theme applied consistently
- Export functionality
- Performance optimized

---

### **Phase 5: Advanced Features (Weeks 10-11)**
**Goal**: Add CRUD manager and configuration editor

#### Tasks:
1. Build database CRUD modal
2. Implement table browser
3. Create configuration editor
4. Add file import/export
5. Build statistics dashboard
6. Implement search and filtering

**Deliverables**:
- Database manager working
- Configuration editor functional
- Statistics displayed
- Import/Export working

---

### **Phase 6: Polish & Testing (Weeks 12-13)**
**Goal**: Refinement and quality assurance

#### Tasks:
1. Comprehensive testing (unit, integration, e2e)
2. Performance optimization
3. UI/UX refinement
4. Documentation
5. Bug fixes
6. Accessibility improvements

**Deliverables**:
- Test coverage >80%
- Performance benchmarks met
- User documentation
- Deployment ready

---

### **Phase 7: Deployment (Week 14)**
**Goal**: Production deployment

#### Tasks:
1. Set up hosting (Reflex Cloud / AWS / Azure)
2. Configure production database
3. SSL/Security setup
4. Monitoring and logging
5. Backup strategy
6. User training

**Deliverables**:
- Production deployment
- Monitoring active
- User access configured
- Training materials

---

## 6. Detailed Component Migration

### 6.1 Main Application State

```python
# SeimicDataQCQA/state.py
import reflex as rx
from datetime import datetime, date
from pathlib import Path
import pandas as pd
from typing import Optional, List, Dict

class MainState(rx.State):
    """Main application state management"""
    
    # Database & Configuration
    database_path: str = ""
    databases_list: List[str] = []
    current_project: str = "25BB"
    
    # Date & Navigation
    production_date: date = datetime.now().date()
    available_dates: List[date] = []
    current_date_index: int = 0
    
    # Plot Selection
    plot_type: str = "vp_attributes"  # vp_attributes, vp_histogram, vp_activity, etc.
    current_plot_data: Optional[Dict] = None
    
    # Data
    vp_dataframe: Optional[pd.DataFrame] = None
    node_dataframe: Optional[pd.DataFrame] = None
    
    # UI State
    is_loading: bool = False
    progress_percent: int = 0
    status_message: str = "Ready"
    theme_mode: str = "dark"  # dark or light
    
    # Statistics
    vp_stats: Dict = {}
    node_stats: Dict = {}
    
    def load_database(self, db_path: str):
        """Load database and initialize"""
        self.database_path = db_path
        self.is_loading = True
        # Load available dates from database
        # Update databases_list
        
    def set_production_date(self, new_date: date):
        """Change production date and reload data"""
        self.production_date = new_date
        self.is_loading = True
        return MainState.load_data_for_date
    
    @rx.background
    async def load_data_for_date(self):
        """Background task to load data"""
        async with self:
            # Load VP data
            self.vp_dataframe = get_vp_data_by_date(self.database_path, self.production_date)
            # Load Node data
            self.node_dataframe = get_node_data_by_date(self.database_path, self.production_date)
            # Calculate statistics
            self.calculate_statistics()
            # Generate plot
            self.generate_current_plot()
            self.is_loading = False
    
    def next_date(self):
        """Navigate to next date"""
        if self.current_date_index < len(self.available_dates) - 1:
            self.current_date_index += 1
            self.production_date = self.available_dates[self.current_date_index]
            return MainState.load_data_for_date
    
    def previous_date(self):
        """Navigate to previous date"""
        if self.current_date_index > 0:
            self.current_date_index -= 1
            self.production_date = self.available_dates[self.current_date_index]
            return MainState.load_data_for_date
    
    def set_plot_type(self, plot_type: str):
        """Change plot type"""
        self.plot_type = plot_type
        self.generate_current_plot()
    
    def generate_current_plot(self):
        """Generate plot data based on current type"""
        # Generate Plotly figure data
        pass
    
    def calculate_statistics(self):
        """Calculate QC statistics"""
        # Calculate VP stats
        # Calculate Node stats
        pass
    
    def toggle_theme(self):
        """Toggle between dark and light theme"""
        self.theme_mode = "light" if self.theme_mode == "dark" else "dark"
```

### 6.2 Main UI Layout

```python
# SeimicDataQCQA/SeimicDataQCQA.py
import reflex as rx
from .state import MainState
from .components import (
    navbar,
    date_selector,
    database_selector,
    plot_type_selector,
    plot_display,
    statistics_panel,
    navigation_controls,
)

def index() -> rx.Component:
    """Main application page"""
    return rx.container(
        # Navbar with theme toggle
        navbar(),
        
        rx.grid(
            # Left Panel - Controls
            rx.box(
                rx.vstack(
                    # Database Selection
                    database_selector(),
                    
                    # Date Selection
                    date_selector(),
                    
                    # Navigation Controls
                    navigation_controls(),
                    
                    # Plot Type Selection
                    plot_type_selector(),
                    
                    # Statistics Panel
                    statistics_panel(),
                    
                    spacing="4",
                    width="100%",
                ),
                padding="4",
                bg=rx.color("gray", 2),
                border_radius="lg",
            ),
            
            # Right Panel - Plot Display
            rx.box(
                plot_display(),
                padding="4",
                bg=rx.color("gray", 2),
                border_radius="lg",
            ),
            
            columns="2",
            gap="4",
            width="100%",
        ),
        
        # Loading Overlay
        rx.cond(
            MainState.is_loading,
            rx.center(
                rx.vstack(
                    rx.spinner(size="3"),
                    rx.text(MainState.status_message),
                    rx.progress(value=MainState.progress_percent),
                ),
                position="fixed",
                top="0",
                left="0",
                right="0",
                bottom="0",
                bg="rgba(0, 0, 0, 0.5)",
                z_index="1000",
            ),
        ),
        
        max_width="100vw",
        padding="4",
    )

app = rx.App()
app.add_page(index)
```

### 6.3 Component Examples

```python
# SeimicDataQCQA/components/navbar.py
import reflex as rx
from ..state import MainState

def navbar() -> rx.Component:
    """Top navigation bar"""
    return rx.hstack(
        rx.heading("SeismicDataQCQA", size="7"),
        rx.spacer(),
        rx.hstack(
            rx.text(f"Project: {MainState.current_project}"),
            rx.icon_button(
                rx.icon("moon"),
                on_click=MainState.toggle_theme,
                variant="ghost",
            ),
            spacing="4",
        ),
        width="100%",
        padding="4",
        bg=rx.color("accent", 3),
        border_radius="lg",
        margin_bottom="4",
    )

# SeimicDataQCQA/components/date_selector.py
def date_selector() -> rx.Component:
    """Date selection component"""
    return rx.vstack(
        rx.heading("Production Date", size="4"),
        rx.date_picker(
            value=MainState.production_date,
            on_change=MainState.set_production_date,
        ),
        rx.text(
            f"Date {MainState.current_date_index + 1} of {len(MainState.available_dates)}",
            size="2",
            color=rx.color("gray", 11),
        ),
        spacing="2",
        width="100%",
    )

# SeimicDataQCQA/components/navigation_controls.py
def navigation_controls() -> rx.Component:
    """Previous/Next date navigation"""
    return rx.hstack(
        rx.button(
            rx.icon("chevron-left"),
            "Previous",
            on_click=MainState.previous_date,
            disabled=MainState.current_date_index == 0,
            variant="soft",
        ),
        rx.button(
            "Next",
            rx.icon("chevron-right"),
            on_click=MainState.next_date,
            disabled=MainState.current_date_index >= len(MainState.available_dates) - 1,
            variant="soft",
        ),
        spacing="2",
        width="100%",
    )

# SeimicDataQCQA/components/plot_type_selector.py
def plot_type_selector() -> rx.Component:
    """Plot type selection radio group"""
    return rx.vstack(
        rx.heading("Plot Type", size="4"),
        rx.radio_group(
            [
                "VP Attributes",
                "VP Histogram",
                "VP Activity",
                "VP Errors",
                "Node Attributes",
                "Node Histogram",
            ],
            value=MainState.plot_type,
            on_change=MainState.set_plot_type,
        ),
        spacing="2",
        width="100%",
    )

# SeimicDataQCQA/components/plot_display.py
def plot_display() -> rx.Component:
    """Main plot display area"""
    return rx.box(
        rx.cond(
            MainState.current_plot_data,
            rx.plotly(data=MainState.current_plot_data),
            rx.center(
                rx.text("Select a date and plot type to view data"),
                height="600px",
            ),
        ),
        width="100%",
        min_height="600px",
    )

# SeimicDataQCQA/components/statistics_panel.py
def statistics_panel() -> rx.Component:
    """QC Statistics display"""
    return rx.vstack(
        rx.heading("QC Statistics", size="4"),
        
        # VP Statistics
        rx.cond(
            MainState.vp_stats,
            rx.vstack(
                rx.text("VP Data", weight="bold"),
                rx.grid(
                    stat_card("Total VPs", MainState.vp_stats.get("total", 0)),
                    stat_card("Passed", MainState.vp_stats.get("passed", 0), "green"),
                    stat_card("Failed", MainState.vp_stats.get("failed", 0), "red"),
                    columns="3",
                    gap="2",
                ),
                spacing="2",
            ),
        ),
        
        # Node Statistics
        rx.cond(
            MainState.node_stats,
            rx.vstack(
                rx.text("Node Data", weight="bold"),
                rx.grid(
                    stat_card("Total Nodes", MainState.node_stats.get("total", 0)),
                    stat_card("Passed", MainState.node_stats.get("passed", 0), "green"),
                    stat_card("Failed", MainState.node_stats.get("failed", 0), "red"),
                    columns="3",
                    gap="2",
                ),
                spacing="2",
            ),
        ),
        
        spacing="4",
        width="100%",
    )

def stat_card(label: str, value: any, color: str = "blue") -> rx.Component:
    """Individual stat card"""
    return rx.card(
        rx.vstack(
            rx.text(label, size="2", color=rx.color("gray", 11)),
            rx.text(str(value), size="5", weight="bold", color=rx.color(color, 11)),
            spacing="1",
        ),
    )
```

### 6.4 Plotting Module

```python
# SeimicDataQCQA/plotting/vp_attributes.py
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from typing import Dict

CATPPUCCIN_DARK = {
    'background': '#1e1e2e',
    'surface': '#313244',
    'text': '#cdd6f4',
    'peach': '#fab387',
    'green': '#a6e3a1',
    'red': '#f38ba8',
    'blue': '#89b4fa',
}

def create_vp_attributes_plot(vp_df: pd.DataFrame, production_date, thresholds: Dict) -> go.Figure:
    """Create VP attributes plot with 6 subplots"""
    
    fig = make_subplots(
        rows=3, cols=4,
        subplot_titles=(
            'Average Phase', 'Avg Phase Density',
            'Peak Phase', 'Peak Phase Density',
            'Average Distortion', 'Avg Dist Density',
            'Peak Distortion', 'Peak Dist Density',
            'Average Force', 'Avg Force Density',
            'Peak Force', 'Peak Force Density',
        ),
        specs=[
            [{"type": "scatter"}, {"type": "histogram"}, {"type": "scatter"}, {"type": "histogram"}],
            [{"type": "scatter"}, {"type": "histogram"}, {"type": "scatter"}, {"type": "histogram"}],
            [{"type": "scatter"}, {"type": "histogram"}, {"type": "scatter"}, {"type": "histogram"}],
        ],
        vertical_spacing=0.1,
        horizontal_spacing=0.08,
    )
    
    # Plot Average Phase
    fig.add_trace(
        go.Scatter(
            x=vp_df['station'],
            y=vp_df['avg_phase'],
            mode='markers',
            marker=dict(size=4, color=CATPPUCCIN_DARK['blue']),
            name='Avg Phase',
        ),
        row=1, col=1
    )
    
    # Add threshold line
    fig.add_hline(
        y=thresholds['avg_phase']['max'],
        line_dash="dash",
        line_color=CATPPUCCIN_DARK['red'],
        row=1, col=1
    )
    
    # Add histogram
    fig.add_trace(
        go.Histogram(
            y=vp_df['avg_phase'],
            marker_color=CATPPUCCIN_DARK['peach'],
            name='Avg Phase Dist',
        ),
        row=1, col=2
    )
    
    # ... repeat for other attributes (peak_phase, avg_dist, peak_dist, avg_force, peak_force)
    
    # Update layout with Catppuccin theme
    fig.update_layout(
        title_text=f"VP Attributes - {production_date.strftime('%d %b %Y')} ({len(vp_df)} VPs)",
        showlegend=True,
        plot_bgcolor=CATPPUCCIN_DARK['background'],
        paper_bgcolor=CATPPUCCIN_DARK['surface'],
        font=dict(color=CATPPUCCIN_DARK['text'], family="Roboto"),
        height=900,
    )
    
    return fig

# Similar functions for other plot types:
# - create_vp_activity_plot()
# - create_node_attributes_plot()
# - etc.
```

### 6.5 Database CRUD Manager

```python
# SeimicDataQCQA/components/database_crud.py
import reflex as rx
from ..state import CrudState

class CrudState(rx.State):
    """State for database CRUD operations"""
    
    show_crud_modal: bool = False
    selected_table: str = "vp_records"
    table_data: list[dict] = []
    selected_row: Optional[dict] = None
    
    tables_list: List[str] = [
        "vp_files",
        "vp_records",
        "vaps_files",
        "vaps_records",
        "rcvr_points",
        "node_quantum_files",
        "node_quantum_attributes",
        "sps_files",
        "sps_records",
    ]
    
    def open_crud_modal(self):
        self.show_crud_modal = True
        self.load_table_data()
    
    def close_crud_modal(self):
        self.show_crud_modal = False
    
    def load_table_data(self):
        """Load data from selected table"""
        # Query database and populate table_data
        pass
    
    def create_record(self, data: dict):
        """Create new record"""
        pass
    
    def update_record(self, id: int, data: dict):
        """Update existing record"""
        pass
    
    def delete_record(self, id: int):
        """Delete record"""
        pass

def database_crud_modal() -> rx.Component:
    """Database CRUD modal dialog"""
    return rx.dialog.root(
        rx.dialog.trigger(
            rx.button("Database Manager", variant="soft"),
        ),
        rx.dialog.content(
            rx.dialog.title("Database CRUD Manager"),
            
            rx.vstack(
                # Table selector
                rx.select(
                    CrudState.tables_list,
                    value=CrudState.selected_table,
                    on_change=CrudState.set_selected_table,
                ),
                
                # Data table
                rx.data_table(
                    data=CrudState.table_data,
                    pagination=True,
                    search=True,
                    sort=True,
                ),
                
                # Action buttons
                rx.hstack(
                    rx.button("Create", on_click=CrudState.show_create_form),
                    rx.button("Edit", on_click=CrudState.show_edit_form),
                    rx.button("Delete", on_click=CrudState.delete_selected),
                    rx.button("Export CSV", on_click=CrudState.export_csv),
                    spacing="2",
                ),
                
                spacing="4",
                width="100%",
            ),
            
            max_width="90vw",
            max_height="90vh",
        ),
        open=CrudState.show_crud_modal,
    )
```

---

## 7. File Structure

```
SeimicDataQCQA/
├── .web/                           # Reflex compiled frontend (auto-generated)
├── assets/                         # Static assets
│   ├── images/
│   ├── fonts/
│   │   └── Roboto/                # Roboto font family
│   └── catppuccin_colors.json     # Theme colors
├── SeimicDataQCQA/
│   ├── __init__.py
│   ├── SeimicDataQCQA.py          # Main app entry point
│   │
│   ├── state/                      # State management
│   │   ├── __init__.py
│   │   ├── main_state.py          # Main app state
│   │   ├── crud_state.py          # CRUD operations state
│   │   ├── config_state.py        # Configuration state
│   │   └── plot_state.py          # Plotting state
│   │
│   ├── components/                 # UI components
│   │   ├── __init__.py
│   │   ├── navbar.py              # Top navigation
│   │   ├── sidebar.py             # Control panel
│   │   ├── date_selector.py       # Date picker component
│   │   ├── database_selector.py   # Database selection
│   │   ├── plot_selector.py       # Plot type selection
│   │   ├── navigation.py          # Prev/Next controls
│   │   ├── statistics.py          # Stats display
│   │   ├── plot_display.py        # Main plot area
│   │   ├── database_crud.py       # CRUD modal
│   │   └── config_editor.py       # Config modal
│   │
│   ├── plotting/                   # Plotting modules
│   │   ├── __init__.py
│   │   ├── vp_attributes.py       # VP attribute plots
│   │   ├── vp_histogram.py        # VP histogram plots
│   │   ├── vp_activity.py         # VP activity plots
│   │   ├── vp_errors.py           # VP error analysis
│   │   ├── node_attributes.py     # Node attribute plots
│   │   ├── node_histogram.py      # Node histogram plots
│   │   └── theme.py               # Catppuccin theme for Plotly
│   │
│   ├── database/                   # Database layer
│   │   ├── __init__.py
│   │   ├── models.py              # SQLAlchemy ORM models
│   │   ├── service.py             # Database service layer
│   │   ├── queries.py             # Query helpers
│   │   ├── init_db.py             # Database initialization
│   │   └── session.py             # Session management
│   │
│   ├── core/                       # Core utilities
│   │   ├── __init__.py
│   │   ├── config.py              # Configuration loader
│   │   ├── settings.py            # Settings management
│   │   ├── utils.py               # Utility functions
│   │   ├── stats.py               # Statistics calculations
│   │   └── validators.py          # Data validation
│   │
│   └── pages/                      # Additional pages
│       ├── __init__.py
│       ├── index.py               # Main dashboard
│       ├── admin.py               # Admin panel
│       └── reports.py             # Reports page
│
├── tests/                          # Test suite
│   ├── test_database.py
│   ├── test_plotting.py
│   ├── test_state.py
│   └── test_components.py
│
├── config/                         # Configuration files
│   ├── seis_config.json           # Project configuration
│   └── thresholds.json            # QC thresholds
│
├── data/                           # Data directory (not in version control)
│   └── databases/
│
├── requirements.txt                # Python dependencies
├── rxconfig.py                     # Reflex configuration
├── README.md                       # Documentation
├── MIGRATION_PLAN.md              # This file
└── .gitignore
```

---

## 8. Testing Strategy

### 8.1 Unit Tests

```python
# tests/test_database.py
import pytest
from datetime import date
from SeimicDataQCQA.database.service import DatabaseService
from SeimicDataQCQA.database.models import VpRecord, NodeQuantumAttribute

def test_get_vp_data_by_date(db_session):
    """Test VP data retrieval by date"""
    service = DatabaseService(db_session)
    production_date = date(2025, 11, 10)
    df = service.get_vp_data_by_date(production_date)
    
    assert not df.empty
    assert 'avg_phase' in df.columns
    assert 'peak_force' in df.columns

def test_create_vp_record(db_session):
    """Test VP record creation"""
    service = DatabaseService(db_session)
    data = {
        'line': '1000',
        'vibrator': 'V01',
        'station': '1001',
        'avg_phase': 5.2,
        # ... other fields
    }
    record = service.create_vp_record(data)
    
    assert record.id is not None
    assert record.avg_phase == 5.2

# tests/test_plotting.py
def test_vp_attributes_plot_generation():
    """Test VP attributes plot creation"""
    from SeimicDataQCQA.plotting.vp_attributes import create_vp_attributes_plot
    
    # Mock data
    vp_df = pd.DataFrame({...})
    thresholds = {...}
    
    fig = create_vp_attributes_plot(vp_df, date.today(), thresholds)
    
    assert fig is not None
    assert len(fig.data) > 0

# tests/test_state.py
def test_main_state_date_navigation():
    """Test state date navigation"""
    from SeimicDataQCQA.state.main_state import MainState
    
    state = MainState()
    state.available_dates = [date(2025, 11, i) for i in range(1, 11)]
    state.current_date_index = 5
    
    state.next_date()
    assert state.current_date_index == 6
    
    state.previous_date()
    assert state.current_date_index == 5
```

### 8.2 Integration Tests

- Test full data flow: database → state → UI
- Test plot generation with real data
- Test CRUD operations end-to-end

### 8.3 E2E Tests

- Test user workflows
- Test navigation
- Test data import/export
- Test multiple concurrent users

---

## 9. Deployment Plan

### 9.1 Hosting Options

#### Option 1: Reflex Cloud (Recommended for simplicity)
```bash
# Deploy to Reflex Cloud
reflex deploy
```

**Pros**:
- Easiest deployment
- Managed infrastructure
- Auto-scaling
- Built-in SSL

**Cons**:
- Vendor lock-in
- Cost considerations for large data

#### Option 2: Self-Hosted (AWS/Azure/GCP)

```bash
# Docker deployment
docker build -t seismic-qcqa .
docker run -p 8000:8000 seismic-qcqa
```

**Pros**:
- Full control
- Cost optimization
- Data privacy
- Custom infrastructure

**Cons**:
- More setup complexity
- Maintenance overhead

### 9.2 Production Configuration

```python
# rxconfig.py
import reflex as rx

config = rx.Config(
    app_name="SeimicDataQCQA",
    api_url="https://api.seismicqcqa.com",
    deploy_url="https://seismicqcqa.com",
    backend_port=8000,
    frontend_port=3000,
    db_url="postgresql://user:pass@host:5432/seismic_db",  # Production DB
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
    ],
    # Production settings
    env=rx.Env.PROD,
)
```

### 9.3 Database Migration Strategy

1. **Export existing SQLite data**
   ```python
   # Export script
   import pandas as pd
   from database.models import *
   
   # Export all tables to CSV
   for table in [VpRecord, NodeQuantumAttribute, ...]:
       df = pd.read_sql_table(table.__tablename__, engine)
       df.to_csv(f'backup/{table.__tablename__}.csv', index=False)
   ```

2. **Import to production database**
   ```python
   # Import script
   from sqlalchemy import create_engine
   
   prod_engine = create_engine('postgresql://...')
   
   for csv_file in backup_files:
       df = pd.read_csv(csv_file)
       df.to_sql(table_name, prod_engine, if_exists='append')
   ```

---

## 10. Risk Mitigation

### 10.1 Technical Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| **Spatial data compatibility** | High | Use GeoAlchemy2, test early |
| **Plot performance with large data** | Medium | Implement data pagination, lazy loading |
| **Browser compatibility** | Low | Test on major browsers, use Reflex defaults |
| **Database size** | Medium | Implement data archival, compression |
| **Concurrent users** | Medium | Use proper locking, session management |

### 10.2 Migration Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| **Feature parity gaps** | High | Detailed feature mapping, regular reviews |
| **Data loss during migration** | Critical | Full backups, staged rollout |
| **User adoption** | Medium | Training, documentation, pilot users |
| **Performance degradation** | Medium | Benchmarking, optimization |

### 10.3 Contingency Plans

1. **Rollback Strategy**: Keep PyQt6 app running in parallel during transition
2. **Data Backup**: Daily automated backups
3. **User Support**: Dedicated support channel during migration
4. **Phased Rollout**: Start with pilot group, expand gradually

---

## 11. Success Metrics

### 11.1 Technical Metrics

- ✅ 100% feature parity with SeismicQcTools_Pro
- ✅ <2 second plot load time
- ✅ >80% test coverage
- ✅ Support for 10+ concurrent users
- ✅ 99.9% uptime

### 11.2 User Metrics

- ✅ <1 hour user onboarding time
- ✅ >80% user satisfaction
- ✅ <5 support tickets per week
- ✅ 100% data accuracy vs. desktop app

---

## 12. Next Steps

### Immediate Actions (This Week):

1. ✅ Review this migration plan
2. ⬜ Set up development environment
3. ⬜ Install dependencies (Reflex, SQLAlchemy, Plotly, GeoAlchemy2)
4. ⬜ Create database models
5. ⬜ Initialize git repository
6. ⬜ Create project board for task tracking

### Week 1 Deliverables:

- Complete database models
- Basic Reflex app structure
- Database connection working
- First simple page rendering

---

## Appendix A: Dependencies

```txt
# requirements.txt
reflex>=0.8.19
sqlalchemy>=2.0.29
geoalchemy2>=0.14.0
pandas>=2.2.2
numpy>=1.26.4
plotly>=5.0.0
python-dateutil>=2.9.0
pytz>=2024.1

# Optional for advanced features
openpyxl>=3.1.2          # Excel export
requests>=2.31.0         # API calls
pillow>=10.3.0           # Image processing
```

---

## Appendix B: Learning Resources

- **Reflex Docs**: https://reflex.dev/docs/
- **Plotly Python**: https://plotly.com/python/
- **SQLAlchemy**: https://docs.sqlalchemy.org/
- **GeoAlchemy2**: https://geoalchemy-2.readthedocs.io/

---

## Document Metadata

- **Created**: November 11, 2025
- **Author**: GitHub Copilot
- **Version**: 1.0
- **Status**: Draft for Review
- **Next Review**: Upon approval to start implementation

---

**End of Migration Plan**
