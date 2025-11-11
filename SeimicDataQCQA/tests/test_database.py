"""
Tests for database models and operations.

Run with: pytest tests/test_database.py -v
"""

import pytest
from datetime import datetime, date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from SeimicDataQCQA.database.models import (
    Base, VpRecord, NodeQuantumAttribute, VpFile
)
from SeimicDataQCQA.database.service import DatabaseService


@pytest.fixture
def test_db():
    """Create a test database in memory"""
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


def test_create_vp_file(test_db):
    """Test VP file creation"""
    vp_file = VpFile(
        filename="test_vp.txt",
        upload_date=datetime.now(),
        file_size=1024,
        records_count=10
    )
    test_db.add(vp_file)
    test_db.commit()
    
    assert vp_file.id is not None
    assert vp_file.filename == "test_vp.txt"


def test_create_vp_record(test_db):
    """Test VP record creation"""
    # First create a file
    vp_file = VpFile(filename="test.txt", upload_date=datetime.now())
    test_db.add(vp_file)
    test_db.commit()
    
    # Then create a record
    record_data = {
        'file_id': vp_file.id,
        'line': '1000',
        'vibrator': 'V01',
        'station': '1001',
        'time_break': datetime.now(),
        'avg_phase': 5.2,
        'peak_phase': 10.1,
        'avg_dist': 25.0,
        'peak_dist': 35.0,
        'avg_force': 50.0,
        'peak_force': 80.0,
    }
    
    service = DatabaseService(test_db)
    record = service.create_vp_record(record_data)
    
    assert record.id is not None
    assert record.avg_phase == 5.2
    assert record.station == '1001'


def test_get_vp_data_by_date(test_db):
    """Test retrieving VP data by date"""
    # Create test file and records
    vp_file = VpFile(filename="test.txt", upload_date=datetime.now())
    test_db.add(vp_file)
    test_db.commit()
    
    test_date = date(2025, 11, 11)
    test_datetime = datetime.combine(test_date, datetime.min.time())
    
    record = VpRecord(
        file_id=vp_file.id,
        station='1001',
        time_break=test_datetime,
        avg_phase=5.0,
    )
    test_db.add(record)
    test_db.commit()
    
    # Test retrieval
    service = DatabaseService(test_db)
    df = service.get_vp_data_by_date(test_date)
    
    assert not df.empty
    assert len(df) == 1


def test_create_node_record(test_db):
    """Test Node record creation"""
    from SeimicDataQCQA.database.models import NodeQuantumFile
    
    # Create file first
    node_file = NodeQuantumFile(
        filename="test_node.txt",
        upload_date=datetime.now()
    )
    test_db.add(node_file)
    test_db.commit()
    
    # Create record
    record_data = {
        'file_id': node_file.id,
        'qtm_sn': 'QTM12345',
        'test_time': datetime.now(),
        'frequency': 10.0,
        'damping': 0.7,
        'sensitivity': 0.5,
    }
    
    service = DatabaseService(test_db)
    record = service.create_node_record(record_data)
    
    assert record.id is not None
    assert record.qtm_sn == 'QTM12345'
    assert record.frequency == 10.0


def test_database_stats(test_db):
    """Test database statistics"""
    service = DatabaseService(test_db)
    stats = service.get_database_stats()
    
    assert isinstance(stats, dict)
    assert 'vp_records' in stats
    assert 'node_records' in stats
    assert stats['vp_records'] == 0  # Empty test database


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
