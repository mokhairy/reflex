# Quick Start Guide - SeismicDataQCQA Migration

## Prerequisites

```bash
# Check Python version (need 3.10+)
python --version

# Install Reflex if not already installed
pip install reflex
```

## Setup Steps

### 1. Install All Dependencies

```bash
cd /Users/mkhairy/Documents/GitHub/reflex/SeimicDataQCQA

# Install all required packages
pip install -r requirements.txt
```

### 2. Initialize Database Models (First Task)

Create the database models file:

```bash
mkdir -p SeimicDataQCQA/database
touch SeimicDataQCQA/database/__init__.py
touch SeimicDataQCQA/database/models.py
```

### 3. Run Development Server

```bash
# Start the development server
reflex run

# Or with debugging
reflex run --loglevel debug
```

## Development Workflow

### Phase 1: Database Setup (Week 1-2)

1. **Create ORM Models**
   - Copy schema from SeismicQcTools_Pro
   - Define SQLAlchemy models
   - Add GeoAlchemy2 for spatial data

2. **Database Service Layer**
   - CRUD operations
   - Query functions
   - Session management

### Phase 2: Basic UI (Week 3-4)

1. **Main Layout**
   ```python
   # Test with simple components
   reflex run
   ```

2. **State Management**
   - Create MainState class
   - Add event handlers
   - Test reactivity

### Phase 3: Plotting (Week 5-7)

1. **Convert Matplotlib to Plotly**
   - Start with VP Attributes
   - Apply Catppuccin theme
   - Test interactivity

## Useful Commands

```bash
# Create new page
reflex page new [page_name]

# Check Reflex version
reflex --version

# Clean build files
reflex clean

# Export for production
reflex export

# Deploy to Reflex Cloud
reflex deploy
```

## File Structure to Create

```
SeimicDataQCQA/
├── SeimicDataQCQA/
│   ├── __init__.py
│   ├── SeimicDataQCQA.py          # ← Start here
│   ├── state/
│   │   └── main_state.py          # ← Then create this
│   ├── database/
│   │   └── models.py              # ← First task
│   ├── components/
│   │   ├── navbar.py
│   │   └── date_selector.py
│   └── plotting/
│       └── vp_attributes.py
```

## Testing

```bash
# Run tests
pytest tests/

# With coverage
pytest --cov=SeimicDataQCQA tests/
```

## Common Issues & Solutions

### Issue: Spatial extension not loading
**Solution**: Install GeoAlchemy2 and ensure SpatiaLite is available

```bash
# macOS
brew install spatialite-tools

# Install Python package
pip install geoalchemy2
```

### Issue: Plotly not rendering
**Solution**: Ensure Plotly is installed and check browser console

```bash
pip install plotly
```

### Issue: State not updating
**Solution**: Ensure you're using `async with self:` in background tasks

## Next Steps

1. Read `MIGRATION_PLAN.md` for full details
2. Start with Phase 1: Database models
3. Test each component incrementally
4. Refer to Reflex docs: https://reflex.dev/docs/

## Getting Help

- Reflex Discord: https://discord.gg/T5WSbC2YtQ
- Documentation: https://reflex.dev/docs/
- GitHub Issues: https://github.com/reflex-dev/reflex/issues
