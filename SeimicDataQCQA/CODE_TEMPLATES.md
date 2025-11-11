# Code Templates - Quick Start

This file contains ready-to-use code templates for Phase 1 implementation.

---

## 1. Database Models Template

```python
# SeimicDataQCQA/database/models.py
"""
SQLAlchemy ORM models for seismic QC database.
Migrated from SeismicQcTools_Pro schema.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry

Base = declarative_base()

class VpFile(Base):
    """VP file metadata"""
    __tablename__ = 'vp_files'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String, nullable=False)
    upload_date = Column(DateTime)
    file_size = Column(Integer)
    records_count = Column(Integer)
    
    # Relationship
    records = relationship("VpRecord", back_populates="file", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<VpFile(id={self.id}, filename='{self.filename}')>"


class VpRecord(Base):
    """VP performance records"""
    __tablename__ = 'vp_records'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    file_id = Column(Integer, ForeignKey('vp_files.id', ondelete='CASCADE'))
    
    # VP Identification
    line = Column(String)
    vibrator = Column(String)
    fleet_nr = Column(Integer)
    station = Column(String)
    time_break = Column(DateTime)
    
    # QC Attributes
    avg_phase = Column(Float)
    peak_phase = Column(Float)
    avg_dist = Column(Float)
    peak_dist = Column(Float)
    avg_force = Column(Float)
    peak_force = Column(Float)
    avg_stiffness = Column(Float)
    avg_viscosity = Column(Float)
    
    # Location
    easting = Column(Float)
    northing = Column(Float)
    elevation = Column(Float)
    
    # Relationship
    file = relationship("VpFile", back_populates="records")
    
    def __repr__(self):
        return f"<VpRecord(station='{self.station}', time='{self.time_break}')>"


class VapsFile(Base):
    """VAPS file metadata"""
    __tablename__ = 'vaps_files'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String, nullable=False)
    upload_date = Column(DateTime)
    
    records = relationship("VapsRecord", back_populates="file", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<VapsFile(id={self.id}, filename='{self.filename}')>"


class VapsRecord(Base):
    """VAPS detailed parameters"""
    __tablename__ = 'vaps_records'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    file_id = Column(Integer, ForeignKey('vaps_files.id', ondelete='CASCADE'))
    
    # Same fields as VpRecord plus additional VAPS-specific fields
    line = Column(String)
    vibrator = Column(String)
    fleet_nr = Column(Integer)
    station = Column(String)
    time_break = Column(DateTime)
    
    avg_phase = Column(Float)
    peak_phase = Column(Float)
    avg_dist = Column(Float)
    peak_dist = Column(Float)
    avg_force = Column(Float)
    peak_force = Column(Float)
    avg_stiffness = Column(Float)
    avg_viscosity = Column(Float)
    
    easting = Column(Float)
    northing = Column(Float)
    elevation = Column(Float)
    
    # Additional VAPS fields (add as needed)
    
    file = relationship("VapsFile", back_populates="records")
    
    def __repr__(self):
        return f"<VapsRecord(station='{self.station}')>"


class RcvrPoint(Base):
    """Receiver points with spatial geometry"""
    __tablename__ = 'rcvr_points'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    point_id = Column(String, unique=True)
    line = Column(String)
    station = Column(String)
    
    # Spatial column (EPSG:3440 - adjust SRID as needed)
    geometry = Column(Geometry('POINT', srid=3440))
    
    # Coordinates (for non-spatial queries)
    easting = Column(Float)
    northing = Column(Float)
    elevation = Column(Float)
    
    status = Column(String)
    deployment_date = Column(DateTime)
    
    def __repr__(self):
        return f"<RcvrPoint(point_id='{self.point_id}', line='{self.line}')>"


class NodeQuantumFile(Base):
    """Node quantum test file metadata"""
    __tablename__ = 'node_quantum_files'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String, nullable=False)
    upload_date = Column(DateTime)
    test_date = Column(DateTime)
    
    attributes = relationship("NodeQuantumAttribute", back_populates="file", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<NodeQuantumFile(filename='{self.filename}')>"


class NodeQuantumAttribute(Base):
    """Node quantum QC attributes (BITS reports)"""
    __tablename__ = 'node_quantum_attributes'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    file_id = Column(Integer, ForeignKey('node_quantum_files.id', ondelete='CASCADE'))
    
    # Node Identification
    qtm_sn = Column(String)  # Quantum serial number
    test_time = Column(DateTime)
    bits_type = Column(String)  # Type of BITS test
    
    # QC Metrics
    frequency = Column(Float)
    damping = Column(Float)
    sensitivity = Column(Float)
    resistance = Column(Float)
    thd = Column(Float)  # Total Harmonic Distortion
    noise = Column(Float)
    tilt = Column(Float)
    
    # Relationship
    file = relationship("NodeQuantumFile", back_populates="attributes")
    
    def __repr__(self):
        return f"<NodeQuantumAttribute(qtm_sn='{self.qtm_sn}', test_time='{self.test_time}')>"


class SpsFile(Base):
    """SPS file metadata"""
    __tablename__ = 'sps_files'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String, nullable=False)
    upload_date = Column(DateTime)
    sps_type = Column(String)  # S, R, X records
    
    records = relationship("SpsRecord", back_populates="file", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<SpsFile(filename='{self.filename}', type='{self.sps_type}')>"


class SpsRecord(Base):
    """SPS survey point records"""
    __tablename__ = 'sps_records'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    file_id = Column(Integer, ForeignKey('sps_files.id', ondelete='CASCADE'))
    
    record_type = Column(String)  # S, R, or X
    line = Column(String)
    point = Column(String)
    index = Column(Integer)
    
    easting = Column(Float)
    northing = Column(Float)
    elevation = Column(Float)
    
    # Relationship
    file = relationship("SpsFile", back_populates="records")
    
    def __repr__(self):
        return f"<SpsRecord(type='{self.record_type}', line='{self.line}', point='{self.point}')>"
```

---

## 2. Database Initialization Template

```python
# SeimicDataQCQA/database/init_db.py
"""
Database initialization script.
Creates all tables with spatial support.
"""
import sys
from pathlib import Path
from sqlalchemy import create_engine, event
from .models import Base

def init_spatialite(dbapi_conn, connection_record):
    """Load SpatiaLite extension"""
    dbapi_conn.enable_load_extension(True)
    # Try common spatialite library names
    for lib in ['mod_spatialite', 'libspatialite']:
        try:
            dbapi_conn.load_extension(lib)
            print(f"✓ Loaded {lib}")
            break
        except Exception as e:
            continue
    dbapi_conn.enable_load_extension(False)


def init_database(db_path: str = "data/seismic_qc.db"):
    """Initialize database with all tables"""
    db_file = Path(db_path)
    db_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Create engine with spatialite
    engine = create_engine(f'sqlite:///{db_path}')
    
    # Load spatialite extension
    event.listen(engine, "connect", init_spatialite)
    
    # Initialize spatial metadata (required for GeoAlchemy2)
    from sqlalchemy import text
    with engine.connect() as conn:
        try:
            conn.execute(text("SELECT InitSpatialMetaData(1);"))
            conn.commit()
            print("✓ Spatial metadata initialized")
        except Exception as e:
            print(f"Note: {e}")
    
    # Create all tables
    Base.metadata.create_all(engine)
    print("✓ All tables created")
    
    return engine


def drop_all_tables(db_path: str = "data/seismic_qc.db", confirm: bool = True):
    """Drop all tables (DESTRUCTIVE)"""
    if confirm:
        response = input("⚠️  This will DELETE ALL DATA. Type 'YES' to confirm: ")
        if response != "YES":
            print("Cancelled.")
            return
    
    engine = create_engine(f'sqlite:///{db_path}')
    Base.metadata.drop_all(engine)
    print("✓ All tables dropped")


def verify_tables(db_path: str = "data/seismic_qc.db"):
    """Verify all tables exist"""
    from sqlalchemy import inspect
    
    engine = create_engine(f'sqlite:///{db_path}')
    inspector = inspect(engine)
    
    tables = inspector.get_table_names()
    expected = [
        'vp_files', 'vp_records',
        'vaps_files', 'vaps_records',
        'rcvr_points',
        'node_quantum_files', 'node_quantum_attributes',
        'sps_files', 'sps_records'
    ]
    
    print("\nTable Verification:")
    print("-" * 50)
    for table in expected:
        exists = "✓" if table in tables else "✗"
        print(f"{exists} {table}")
    
    print("\nSpatial Columns:")
    print("-" * 50)
    with engine.connect() as conn:
        try:
            result = conn.execute(text("SELECT * FROM geometry_columns;"))
            for row in result:
                print(f"✓ {row}")
        except Exception as e:
            print(f"⚠️  No spatial columns found: {e}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Database initialization")
    parser.add_argument("--drop", action="store_true", help="Drop all tables")
    parser.add_argument("--verify", action="store_true", help="Verify tables")
    parser.add_argument("--db", default="data/seismic_qc.db", help="Database path")
    
    args = parser.parse_args()
    
    if args.drop:
        drop_all_tables(args.db)
    elif args.verify:
        verify_tables(args.db)
    else:
        init_database(args.db)
        verify_tables(args.db)
```

---

## 3. Database Service Template

```python
# SeimicDataQCQA/database/service.py
"""
Database service layer for CRUD operations.
"""
from typing import Optional, List
from datetime import date, datetime
import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy import and_

from .models import (
    VpFile, VpRecord,
    VapsFile, VapsRecord,
    NodeQuantumFile, NodeQuantumAttribute,
    RcvrPoint,
    SpsFile, SpsRecord
)


class DatabaseService:
    """Service layer for database operations"""
    
    def __init__(self, session: Session):
        self.session = session
    
    # ==================== VP OPERATIONS ====================
    
    def get_vp_data_by_date(self, production_date: date) -> pd.DataFrame:
        """Get VP records for a specific date"""
        start_time = datetime.combine(production_date, datetime.min.time())
        end_time = datetime.combine(production_date, datetime.max.time())
        
        query = self.session.query(VpRecord).filter(
            and_(
                VpRecord.time_break >= start_time,
                VpRecord.time_break <= end_time
            )
        )
        
        df = pd.read_sql(query.statement, self.session.bind)
        return df
    
    def create_vp_record(self, data: dict) -> VpRecord:
        """Create new VP record"""
        record = VpRecord(**data)
        self.session.add(record)
        self.session.commit()
        self.session.refresh(record)
        return record
    
    def update_vp_record(self, record_id: int, data: dict) -> Optional[VpRecord]:
        """Update existing VP record"""
        record = self.session.query(VpRecord).filter_by(id=record_id).first()
        if record:
            for key, value in data.items():
                if hasattr(record, key):
                    setattr(record, key, value)
            self.session.commit()
            self.session.refresh(record)
        return record
    
    def delete_vp_record(self, record_id: int) -> bool:
        """Delete VP record"""
        record = self.session.query(VpRecord).filter_by(id=record_id).first()
        if record:
            self.session.delete(record)
            self.session.commit()
            return True
        return False
    
    # ==================== NODE OPERATIONS ====================
    
    def get_node_data_by_date(self, production_date: date) -> pd.DataFrame:
        """Get Node records for a specific date"""
        start_time = datetime.combine(production_date, datetime.min.time())
        end_time = datetime.combine(production_date, datetime.max.time())
        
        query = self.session.query(NodeQuantumAttribute).filter(
            and_(
                NodeQuantumAttribute.test_time >= start_time,
                NodeQuantumAttribute.test_time <= end_time
            )
        )
        
        df = pd.read_sql(query.statement, self.session.bind)
        return df
    
    def create_node_record(self, data: dict) -> NodeQuantumAttribute:
        """Create new Node record"""
        record = NodeQuantumAttribute(**data)
        self.session.add(record)
        self.session.commit()
        self.session.refresh(record)
        return record
    
    # ==================== VAPS OPERATIONS ====================
    
    def get_vaps_data_by_date(self, production_date: date) -> pd.DataFrame:
        """Get VAPS records for a specific date"""
        start_time = datetime.combine(production_date, datetime.min.time())
        end_time = datetime.combine(production_date, datetime.max.time())
        
        query = self.session.query(VapsRecord).filter(
            and_(
                VapsRecord.time_break >= start_time,
                VapsRecord.time_break <= end_time
            )
        )
        
        df = pd.read_sql(query.statement, self.session.bind)
        return df
    
    # ==================== UTILITY METHODS ====================
    
    def get_available_dates(self, data_type: str = "vp") -> List[date]:
        """Get list of dates with available data"""
        if data_type.lower() == "vp":
            query = self.session.query(VpRecord.time_break).distinct()
        elif data_type.lower() == "node":
            query = self.session.query(NodeQuantumAttribute.test_time).distinct()
        else:
            return []
        
        dates = [row[0].date() for row in query.all() if row[0]]
        return sorted(set(dates))
    
    def get_table_count(self, table_name: str) -> int:
        """Get record count for a table"""
        model_map = {
            'vp_records': VpRecord,
            'vaps_records': VapsRecord,
            'node_quantum_attributes': NodeQuantumAttribute,
            'rcvr_points': RcvrPoint,
        }
        
        model = model_map.get(table_name)
        if model:
            return self.session.query(model).count()
        return 0
```

---

## 4. Session Management Template

```python
# SeimicDataQCQA/database/session.py
"""
Database session management.
"""
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from pathlib import Path
from typing import Generator


def init_spatialite(dbapi_conn, connection_record):
    """Load SpatiaLite extension"""
    dbapi_conn.enable_load_extension(True)
    try:
        dbapi_conn.load_extension('mod_spatialite')
    except:
        try:
            dbapi_conn.load_extension('libspatialite')
        except:
            pass
    dbapi_conn.enable_load_extension(False)


def get_engine(db_path: str):
    """Get SQLAlchemy engine with spatialite support"""
    engine = create_engine(
        f'sqlite:///{db_path}',
        echo=False,  # Set to True for SQL debugging
        pool_pre_ping=True,
    )
    event.listen(engine, "connect", init_spatialite)
    return engine


def get_session(db_path: str) -> Session:
    """Get database session"""
    engine = get_engine(db_path)
    SessionLocal = sessionmaker(bind=engine)
    return SessionLocal()


def get_session_generator(db_path: str) -> Generator[Session, None, None]:
    """Get session generator (for dependency injection)"""
    session = get_session(db_path)
    try:
        yield session
    finally:
        session.close()
```

---

## 5. Basic Reflex App Template

```python
# SeimicDataQCQA/SeimicDataQCQA.py
"""
Main Reflex application for Seismic Data QC/QA.
Migrated from SeismicQcTools_Pro (PyQt6) to web app.
"""
import reflex as rx
from datetime import datetime, date
from typing import Optional
import pandas as pd

from rxconfig import config


class MainState(rx.State):
    """Main application state"""
    
    # Database & Config
    database_path: str = "data/seismic_qc.db"
    current_project: str = "25BB"
    
    # Date Selection
    production_date: date = datetime.now().date()
    current_date_str: str = datetime.now().strftime("%Y-%m-%d")
    
    # UI State
    is_loading: bool = False
    status_message: str = "Ready"
    progress: int = 0
    
    # Data
    vp_data_count: int = 0
    node_data_count: int = 0
    
    def set_production_date(self, new_date: str):
        """Update production date"""
        self.production_date = datetime.strptime(new_date, "%Y-%m-%d").date()
        self.current_date_str = new_date
        self.status_message = f"Date set to {new_date}"
        # Load data for this date
        return MainState.load_data
    
    @rx.background
    async def load_data(self):
        """Load data for selected date (background task)"""
        async with self:
            self.is_loading = True
            self.status_message = "Loading data..."
            
            # Simulate data loading (replace with actual DB calls)
            import asyncio
            await asyncio.sleep(1)
            
            # TODO: Call database service
            # service = DatabaseService(session)
            # vp_df = service.get_vp_data_by_date(self.production_date)
            
            self.vp_data_count = 0  # Replace with len(vp_df)
            self.node_data_count = 0
            
            self.is_loading = False
            self.status_message = f"Loaded {self.vp_data_count} VP records"
    
    def toggle_theme(self):
        """Toggle dark/light theme"""
        rx.toggle_color_mode()


def navbar() -> rx.Component:
    """Top navigation bar"""
    return rx.hstack(
        rx.heading("SeismicDataQCQA", size="7"),
        rx.spacer(),
        rx.hstack(
            rx.text(f"Project: {MainState.current_project}", size="3"),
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
    )


def date_selector() -> rx.Component:
    """Date selection component"""
    return rx.vstack(
        rx.heading("Production Date", size="4"),
        rx.input(
            type="date",
            value=MainState.current_date_str,
            on_change=MainState.set_production_date,
            width="100%",
        ),
        rx.text(
            MainState.status_message,
            size="2",
            color=rx.color("gray", 11),
        ),
        spacing="2",
        width="100%",
    )


def stats_display() -> rx.Component:
    """Statistics display"""
    return rx.vstack(
        rx.heading("Data Summary", size="4"),
        rx.card(
            rx.vstack(
                rx.text("VP Records", size="2"),
                rx.text(MainState.vp_data_count, size="6", weight="bold"),
                spacing="1",
            ),
        ),
        rx.card(
            rx.vstack(
                rx.text("Node Records", size="2"),
                rx.text(MainState.node_data_count, size="6", weight="bold"),
                spacing="1",
            ),
        ),
        spacing="4",
        width="100%",
    )


def index() -> rx.Component:
    """Main application page"""
    return rx.container(
        navbar(),
        
        rx.grid(
            # Left Panel - Controls
            rx.box(
                rx.vstack(
                    date_selector(),
                    stats_display(),
                    spacing="4",
                    width="100%",
                ),
                padding="4",
                bg=rx.color("gray", 2),
                border_radius="lg",
            ),
            
            # Right Panel - Plot Area (placeholder)
            rx.box(
                rx.center(
                    rx.cond(
                        MainState.is_loading,
                        rx.vstack(
                            rx.spinner(size="3"),
                            rx.text("Loading..."),
                            spacing="2",
                        ),
                        rx.text(
                            "Select a date to view plots",
                            size="5",
                            color=rx.color("gray", 11),
                        ),
                    ),
                    height="600px",
                ),
                padding="4",
                bg=rx.color("gray", 2),
                border_radius="lg",
            ),
            
            columns="2",
            gap="4",
            width="100%",
        ),
        
        max_width="100vw",
        padding="4",
    )


app = rx.App()
app.add_page(index)
```

---

## 6. Configuration Template

```python
# SeimicDataQCQA/core/config.py
"""
Configuration management.
"""
import json
from pathlib import Path
from typing import Dict, Any


def load_config(config_path: str = "config/seis_config.json") -> Dict[str, Any]:
    """Load configuration from JSON file"""
    config_file = Path(config_path)
    
    if not config_file.exists():
        # Return default config
        return get_default_config()
    
    with open(config_file, 'r') as f:
        config = json.load(f)
    
    return config


def get_default_config() -> Dict[str, Any]:
    """Get default configuration"""
    return {
        "prefix": "25BB",
        "general": {
            "FLEETS": 15,
            "SWEEP_TIME": 9.0,
            "PAD_DOWN_TIME": 2.5,
        },
        "vp_thresholds": {
            "avg_phase": {"max": 6.0},
            "peak_phase": {"max": 12.0},
            "avg_dist": {"max": 30.0},
            "peak_dist": {"max": 40.0},
            "avg_force": {"min": 42.0},
            "peak_force": {"min": 75.0},
        },
        "node_thresholds": {
            "frequency": {"min": 9.5, "max": 10.5},
            "damping": {"min": 0.6, "max": 0.75},
            "sensitivity": {"min": 0.3, "max": 0.7},
            "thd": {"max": 2.0},
            "noise": {"max": 5.0},
            "tilt": {"max": 15.0},
        },
    }


def save_config(config: Dict[str, Any], config_path: str = "config/seis_config.json"):
    """Save configuration to JSON file"""
    config_file = Path(config_path)
    config_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(config_file, 'w') as f:
        json.dump(config, f, indent=4)
```

---

## Usage Instructions

1. **Copy templates to your project**:
   - Copy each code block to the corresponding file path
   - Create directories as needed: `mkdir -p SeimicDataQCQA/database`

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Initialize database**:
   ```bash
   python -m SeimicDataQCQA.database.init_db
   ```

4. **Run the app**:
   ```bash
   reflex run
   ```

5. **Test in browser**:
   - Open http://localhost:3000
   - Try changing the date
   - Check console for state updates

---

## Next Steps

After implementing these templates:
1. Add actual data loading in `MainState.load_data()`
2. Create plotting components
3. Add more UI controls
4. Implement CRUD operations
5. Add data import functionality

Refer to `MIGRATION_PLAN.md` for the complete roadmap!
