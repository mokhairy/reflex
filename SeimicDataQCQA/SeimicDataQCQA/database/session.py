"""
Database session management.

Author: Mohamed Khairy
Date: November 11, 2025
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
    # Ensure parent directory exists
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    
    engine = create_engine(
        f'sqlite:///{db_path}',
        echo=False,  # Set to True for SQL debugging
        pool_pre_ping=True,
        connect_args={"check_same_thread": False}  # Allow multi-threading
    )
    event.listen(engine, "connect", init_spatialite)
    return engine


def get_session(db_path: str) -> Session:
    """Get database session"""
    engine = get_engine(db_path)
    SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    return SessionLocal()


def get_session_generator(db_path: str) -> Generator[Session, None, None]:
    """Get session generator (for dependency injection)"""
    session = get_session(db_path)
    try:
        yield session
    finally:
        session.close()


def ensure_indexes(db_path: str):
    """Ensure database indexes exist for optimal query performance"""
    from sqlalchemy import text
    
    engine = get_engine(db_path)
    
    indexes = [
        # VP Records indexes
        "CREATE INDEX IF NOT EXISTS idx_vp_time_break ON vp_records(time_break);",
        "CREATE INDEX IF NOT EXISTS idx_vp_station ON vp_records(station);",
        "CREATE INDEX IF NOT EXISTS idx_vp_line ON vp_records(line);",
        
        # VAPS Records indexes
        "CREATE INDEX IF NOT EXISTS idx_vaps_time_break ON vaps_records(time_break);",
        "CREATE INDEX IF NOT EXISTS idx_vaps_station ON vaps_records(station);",
        
        # Node Quantum indexes
        "CREATE INDEX IF NOT EXISTS idx_node_test_time ON node_quantum_attributes(test_time);",
        "CREATE INDEX IF NOT EXISTS idx_node_qtm_sn ON node_quantum_attributes(qtm_sn);",
        
        # Receiver Points indexes
        "CREATE INDEX IF NOT EXISTS idx_rcvr_point_id ON rcvr_points(point_id);",
        "CREATE INDEX IF NOT EXISTS idx_rcvr_line ON rcvr_points(line);",
    ]
    
    with engine.connect() as conn:
        for idx_sql in indexes:
            try:
                conn.execute(text(idx_sql))
            except Exception as e:
                pass  # Index might already exist
        conn.commit()
