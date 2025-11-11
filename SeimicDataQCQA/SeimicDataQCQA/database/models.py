"""
SQLAlchemy ORM models for seismic QC database.
Migrated from SeismicQcTools_Pro schema.

Author: Mohamed Khairy
Email: mkhairy@londontrade.ca
Date: November 11, 2025
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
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
    
    # Additional VAPS fields can be added here
    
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
