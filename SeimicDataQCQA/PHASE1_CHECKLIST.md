# Phase 1 Implementation Checklist

**Goal**: Database foundation and basic app structure  
**Duration**: Weeks 1-2  
**Status**: 🟡 Not Started

---

## Week 1: Database Models & Setup

### Day 1-2: Environment Setup
- [ ] Install all dependencies from `requirements.txt`
- [ ] Verify Reflex installation: `reflex --version`
- [ ] Install SpatiaLite extensions (macOS: `brew install spatialite-tools`)
- [ ] Test GeoAlchemy2 import: `python -c "import geoalchemy2"`
- [ ] Create project structure directories
- [ ] Initialize git repository (if not done)

### Day 3-4: Database Models
- [ ] Create `SeimicDataQCQA/database/models.py`
- [ ] Define `Base` from SQLAlchemy
- [ ] Create `VpFile` model
- [ ] Create `VpRecord` model with all fields:
  - [ ] line, vibrator, fleet_nr, station
  - [ ] time_break (DateTime)
  - [ ] avg_phase, peak_phase
  - [ ] avg_dist, peak_dist
  - [ ] avg_force, peak_force
  - [ ] avg_stiffness, avg_viscosity
  - [ ] easting, northing, elevation
- [ ] Create `VapsFile` model
- [ ] Create `VapsRecord` model
- [ ] Create `RcvrPoint` model with Geometry column (EPSG:3440)
- [ ] Create `NodeQuantumFile` model
- [ ] Create `NodeQuantumAttribute` model with fields:
  - [ ] qtm_sn, test_time, bits_type
  - [ ] frequency, damping, sensitivity
  - [ ] resistance, thd, noise, tilt
- [ ] Create `SpsFile` model
- [ ] Create `SpsRecord` model
- [ ] Add foreign key relationships
- [ ] Add `__repr__` methods for debugging

### Day 5: Database Initialization
- [ ] Create `SeimicDataQCQA/database/init_db.py`
- [ ] Implement `init_database()` function
- [ ] Implement `create_all_tables()` function
- [ ] Implement `drop_all_tables()` function (with confirmation)
- [ ] Add spatialite extension initialization
- [ ] Test database creation: `python -m SeimicDataQCQA.database.init_db`
- [ ] Verify tables in SQLite browser
- [ ] Verify spatial columns with `SELECT * FROM geometry_columns`

---

## Week 2: Service Layer & Basic App

### Day 1-2: Database Service Layer
- [ ] Create `SeimicDataQCQA/database/service.py`
- [ ] Create `DatabaseService` class
- [ ] Implement `get_vp_data_by_date(date)` → DataFrame
- [ ] Implement `get_node_data_by_date(date)` → DataFrame
- [ ] Implement `create_vp_record(data)` → VpRecord
- [ ] Implement `update_vp_record(id, data)` → VpRecord
- [ ] Implement `delete_vp_record(id)` → bool
- [ ] Add similar CRUD methods for Node data
- [ ] Create `SeimicDataQCQA/database/session.py`
- [ ] Implement `get_engine(db_path)` function
- [ ] Implement `get_session(db_path)` function
- [ ] Test CRUD operations with sample data

### Day 3: Configuration & Settings
- [ ] Create `SeimicDataQCQA/core/config.py`
- [ ] Implement config file loader (JSON)
- [ ] Create `SeimicDataQCQA/core/settings.py`
- [ ] Define project settings (FLEETS, EPSG, etc.)
- [ ] Create `SeimicDataQCQA/core/utils.py`
- [ ] Implement date utilities
- [ ] Create sample `config/seis_config.json`
- [ ] Test config loading

### Day 4-5: Basic Reflex App
- [ ] Update `SeimicDataQCQA/SeimicDataQCQA.py`
- [ ] Create basic layout with navbar
- [ ] Create `SeimicDataQCQA/state/main_state.py`
- [ ] Define `MainState` class with basic vars:
  - [ ] database_path: str
  - [ ] production_date: date
  - [ ] is_loading: bool
  - [ ] status_message: str
- [ ] Add `load_database()` event handler
- [ ] Add `set_production_date()` event handler
- [ ] Create `SeimicDataQCQA/components/navbar.py`
- [ ] Test basic app: `reflex run`
- [ ] Verify state updates work
- [ ] Test date picker interaction

---

## Week 2 Deliverables Checklist

### Code Deliverables
- [ ] All 9 database models defined
- [ ] Database initialization script working
- [ ] Service layer with CRUD operations
- [ ] Configuration loader functional
- [ ] Basic Reflex app running
- [ ] State management working

### Testing Deliverables
- [ ] Can create database
- [ ] Can insert test records
- [ ] Can query by date
- [ ] Can update records
- [ ] Can delete records
- [ ] App renders without errors
- [ ] Date picker updates state

### Documentation Deliverables
- [ ] Code comments on all models
- [ ] Docstrings on all functions
- [ ] README updated with setup instructions
- [ ] Database schema documented

---

## Validation Tests

Run these tests before moving to Phase 2:

```bash
# 1. Test database creation
python -m SeimicDataQCQA.database.init_db

# 2. Test model imports
python -c "from SeimicDataQCQA.database.models import VpRecord; print('✓ Models OK')"

# 3. Test service layer
python -c "from SeimicDataQCQA.database.service import DatabaseService; print('✓ Service OK')"

# 4. Run Reflex app
reflex run

# 5. Run unit tests (if written)
pytest tests/test_database.py -v
```

---

## Common Issues & Solutions

### Issue: GeoAlchemy2 import error
```bash
# Solution
pip install geoalchemy2
```

### Issue: Spatialite not loading
```bash
# macOS
brew install spatialite-tools libspatialite

# Verify
spatialite --version
```

### Issue: Reflex command not found
```bash
# Solution
pip install --upgrade reflex
# or
python -m reflex run
```

### Issue: Database locked
```bash
# Solution: Close all connections
# Check for open SQLite browsers/tools
```

---

## Phase 1 Success Criteria

✅ **Must Have**:
- All database models created
- Tables exist in SQLite
- CRUD operations work
- Basic Reflex app runs
- State updates correctly

⚠️ **Should Have**:
- Sample data populated
- Unit tests passing
- Configuration working
- Error handling in place

🎯 **Nice to Have**:
- Performance benchmarks
- Data validation
- Migration scripts
- API documentation

---

## Time Estimates

| Task | Estimated Time | Actual Time | Notes |
|------|---------------|-------------|-------|
| Environment setup | 2 hours | | |
| Database models | 8 hours | | |
| Init scripts | 4 hours | | |
| Service layer | 8 hours | | |
| Configuration | 3 hours | | |
| Basic Reflex app | 5 hours | | |
| Testing | 4 hours | | |
| Documentation | 2 hours | | |
| **Total** | **36 hours** | | ~1 week full-time |

---

## Next Phase Preview

After completing Phase 1, you'll move to **Phase 2: Data Layer**:
- Import data from existing database
- Implement all query functions
- Add data validation
- Create import/export utilities
- Build statistics calculations

---

## Notes & Decisions

**Date Started**: _______________  
**Date Completed**: _______________  

**Blockers**:
- 

**Questions**:
- 

**Decisions Made**:
- 

---

## Sign-off

- [ ] All tasks completed
- [ ] Tests passing
- [ ] Documentation updated
- [ ] Ready for Phase 2

**Completed by**: _______________  
**Date**: _______________  
**Reviewer**: _______________
