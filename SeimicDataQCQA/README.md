# SeismicDataQCQA - Web-Based Seismic QC Application

**Reflex-powered web application for seismic data quality control and analysis**

---

## 🎯 Project Overview

SeismicDataQCQA is a comprehensive web application for managing and visualizing seismic acquisition data, migrated from the desktop application **SeismicQcTools_Pro**. Built entirely in **Python** using the **Reflex** framework, it provides multi-user access to seismic QC analysis tools through a modern web interface.

### Key Features

- ✅ **VP (Vibrator Point) Analysis** - Performance metrics and QC validation
- ✅ **Node Quantum Analysis** - Sensor quality metrics (Frequency, Damping, THD, etc.)
- ✅ **VAPS Data Processing** - Vibrator acquisition parameters
- ✅ **Interactive Plotting** - Plotly-powered visualizations with Catppuccin theming
- ✅ **Database CRUD** - Complete data management interface
- ✅ **Spatial Support** - GIS-enabled with GeoAlchemy2
- ✅ **Multi-user** - Web-based team collaboration
- ✅ **Pure Python** - No JavaScript required!

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| **[MIGRATION_PLAN.md](MIGRATION_PLAN.md)** | Complete migration strategy from PyQt6 to Reflex (75+ pages) |
| **[MIGRATION_SUMMARY.md](MIGRATION_SUMMARY.md)** | Executive summary and comparison charts |
| **[QUICK_START.md](QUICK_START.md)** | Fast setup guide and common commands |
| **[PHASE1_CHECKLIST.md](PHASE1_CHECKLIST.md)** | Week-by-week implementation checklist |
| **[CODE_TEMPLATES.md](CODE_TEMPLATES.md)** | Ready-to-use code for Phase 1 |
| **README.md** | This file |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- SpatiaLite (for spatial database support)
- 4GB RAM minimum

### Installation

```bash
# 1. Clone repository
cd /Users/mkhairy/Documents/GitHub/reflex/SeimicDataQCQA

# 2. Install dependencies
pip install -r requirements.txt

# 3. Install SpatiaLite (macOS)
brew install spatialite-tools libspatialite

# 4. Initialize database
python -m SeimicDataQCQA.database.init_db

# 5. Run development server
reflex run
```

### First Run

Open browser to **http://localhost:3000**

---

## 📁 Project Structure

```
SeimicDataQCQA/
├── SeimicDataQCQA/
│   ├── SeimicDataQCQA.py          # Main app entry point
│   ├── state/                      # State management
│   │   └── main_state.py          # Application state
│   ├── database/                   # Database layer
│   │   ├── models.py              # SQLAlchemy ORM models
│   │   ├── service.py             # CRUD operations
│   │   ├── init_db.py             # Database initialization
│   │   └── session.py             # Session management
│   ├── components/                 # UI components
│   │   ├── navbar.py              # Navigation bar
│   │   ├── date_selector.py       # Date picker
│   │   └── ...                    # More components
│   ├── plotting/                   # Plotting modules
│   │   ├── vp_attributes.py       # VP plots
│   │   ├── node_attributes.py     # Node plots
│   │   └── theme.py               # Catppuccin theme
│   └── core/                       # Core utilities
│       ├── config.py              # Configuration
│       └── utils.py               # Utilities
├── config/
│   └── seis_config.json           # Project configuration
├── data/                           # Database files (not in git)
├── tests/                          # Test suite
├── requirements.txt                # Dependencies
├── rxconfig.py                     # Reflex configuration
└── README.md                       # This file
```

---

## 🗄️ Database Schema

### Tables

**VP/Vibrator Data:**
- `vp_files` - VP file metadata
- `vp_records` - Performance records with QC metrics
- `vaps_files` - VAPS metadata
- `vaps_records` - Detailed vibrator parameters

**Node/Receiver Data:**
- `rcvr_points` - Receiver positions with spatial geometry (EPSG:3440)
- `node_quantum_files` - Quantum test file metadata
- `node_quantum_attributes` - BITS QC metrics

**Survey Data:**
- `sps_files` - SPS file metadata
- `sps_records` - Survey point records

### Key Fields

**VP Records:**
- Time, Line, Vibrator, Station
- QC Metrics: avg_phase, peak_phase, avg_dist, peak_dist, avg_force, peak_force
- Location: easting, northing, elevation

**Node Records:**
- QTM Serial, Test Time, BITS Type
- QC Metrics: frequency, damping, sensitivity, resistance, THD, noise, tilt

---

## 🎨 Features (In Development)

### Phase 1: Foundation ✅ (Weeks 1-2)
- [x] Database models defined
- [x] Database initialization
- [ ] Service layer implemented
- [ ] Basic UI layout
- [ ] State management

### Phase 2: Data Layer (Weeks 3-4)
- [ ] CRUD operations
- [ ] Data import functionality
- [ ] Query optimization
- [ ] Statistics calculations

### Phase 3: Core UI (Weeks 5-6)
- [ ] Date picker
- [ ] Database selector
- [ ] Plot navigation
- [ ] Loading states

### Phase 4: Plotting (Weeks 7-9)
- [ ] VP Attributes plots (Plotly)
- [ ] VP Histograms
- [ ] VP Activity timeline
- [ ] Node Attributes plots
- [ ] Node Histograms
- [ ] Catppuccin theme

### Phase 5: Advanced Features (Weeks 10-11)
- [ ] Database CRUD manager
- [ ] Configuration editor
- [ ] File import/export
- [ ] Statistics dashboard

### Phase 6: Testing & Polish (Weeks 12-13)
- [ ] Unit tests
- [ ] Integration tests
- [ ] Performance optimization
- [ ] Documentation

### Phase 7: Deployment (Week 14)
- [ ] Production deployment
- [ ] SSL configuration
- [ ] Monitoring setup
- [ ] User training

---

## 🛠️ Development

### Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=SeimicDataQCQA tests/

# Run specific test file
pytest tests/test_database.py -v
```

### Database Operations

```bash
# Initialize database
python -m SeimicDataQCQA.database.init_db

# Verify tables
python -m SeimicDataQCQA.database.init_db --verify

# Drop all tables (destructive!)
python -m SeimicDataQCQA.database.init_db --drop
```

### Reflex Commands

```bash
# Start development server
reflex run

# Start with debugging
reflex run --loglevel debug

# Clean build files
reflex clean

# Export for production
reflex export

# Deploy to Reflex Cloud
reflex deploy
```

---

## 📊 Tech Stack

| Category | Technology |
|----------|-----------|
| **Framework** | Reflex 0.8.19 |
| **Database** | SQLite + GeoAlchemy2 |
| **ORM** | SQLAlchemy 2.0+ |
| **Data** | Pandas, NumPy |
| **Plotting** | Plotly |
| **Geospatial** | GeoAlchemy2, Shapely |
| **Testing** | Pytest |
| **Language** | Python 3.10+ |

---

## 🔄 Migration from SeismicQcTools_Pro

This project is a **complete rewrite** of the desktop application SeismicQcTools_Pro (PyQt6) as a web application.

### Key Differences

| Aspect | Desktop (Old) | Web (New) |
|--------|---------------|-----------|
| Framework | PyQt6 | Reflex |
| Platform | Desktop only | Any browser |
| Users | Single user | Multi-user |
| Distribution | Executable | URL |
| Updates | Manual | Instant |
| Plotting | Matplotlib | Plotly |

### Why Migrate?

✅ **Accessibility** - Access from anywhere  
✅ **Collaboration** - Team-based workflows  
✅ **Deployment** - Single deployment point  
✅ **Maintenance** - Easier updates  
✅ **Scalability** - Cloud infrastructure  

See **[MIGRATION_PLAN.md](MIGRATION_PLAN.md)** for complete details.

---

## 📈 Roadmap

### Q1 2026
- ✅ Complete Phase 1: Database & Foundation
- ⬜ Complete Phase 2: Data Layer
- ⬜ Complete Phase 3: Core UI

### Q2 2026
- ⬜ Complete Phase 4: Plotting System
- ⬜ Complete Phase 5: Advanced Features
- ⬜ Beta release for testing

### Q3 2026
- ⬜ Complete Phase 6: Testing & Polish
- ⬜ Production deployment
- ⬜ User migration from desktop app

---

## 🤝 Contributing

Currently in active development. Contact project owner for contribution guidelines.

---

## 📝 License

Proprietary - Copyright 2025

---

## 👤 Contact

**Project Lead:** Mohamed Khairy  
**Email:** mkhairy@londontrade.ca  
**Original Desktop App:** SeismicQcTools_Pro v2.6.1

---

## 🙏 Acknowledgments

- **Reflex Team** - For the amazing Python web framework
- **Plotly** - For interactive plotting capabilities
- **SQLAlchemy** - For robust ORM
- **SeismicQcTools_Pro** - The foundation this project builds upon

---

## 📚 Learning Resources

- **Reflex Docs:** https://reflex.dev/docs/
- **Plotly Python:** https://plotly.com/python/
- **SQLAlchemy:** https://docs.sqlalchemy.org/
- **GeoAlchemy2:** https://geoalchemy-2.readthedocs.io/

---

## ⚡ Status

**Current Phase:** Phase 1 - Foundation  
**Progress:** 20% Complete  
**Target Completion:** Q3 2026  
**Status:** 🟡 In Development

---

**Last Updated:** November 11, 2025
