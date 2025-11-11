# Data Import Guide

## Overview

The SeismicDataQCQA application supports importing **4 different file types** for seismic data quality control:

1. **VP (Vibrator Point)** - Shot point QC data
2. **VAPS (Vibrator Auxiliary Parameter System)** - Advanced vibrator parameters
3. **Node Quantum** - Receiver node QC data
4. **SPS** - Survey Parameter Sheet (geometry data)

## How to Import Files

### Step 1: Navigate to Import Tab

1. Open the application at `http://localhost:3000`
2. Click on the **"Import"** tab in the main navigation

### Step 2: Configure Import Settings

Before uploading, set these parameters:

#### File Type
Select the type of data you're importing:
- **VP** - For vibrator point CSV or fixed-width text files
- **VAPS** - For VAPS CSV files
- **Node Quantum** - For node QC CSV files  
- **SPS** - For SPS geometry files (.sps extension)

#### Production Date
- Set the date this data was collected
- Used for organizing and filtering data
- Format: YYYY-MM-DD

#### Project Name
- Enter your project identifier (e.g., "25BB")
- Used for organizing data by survey

### Step 3: Upload File

1. **Select File**: Click "Select File" button or drag and drop
2. **Accepted Formats**:
   - VP: `.csv`, `.txt`, `.dat`
   - VAPS: `.csv`
   - Node: `.csv`
   - SPS: `.sps`
3. **Max Size**: 100 MB per file
4. Click **"Start Import"** button

### Step 4: Monitor Progress

- Progress bar shows upload and processing status
- Status messages indicate current operation:
  - "Uploading file..."
  - "File uploaded, starting import..."
  - "Importing [Type] data..."
  - "✅ Successfully imported X records"

### Step 5: Check Results

- **Import Log** shows all recent imports with timestamps
- Success: ✅ Green checkmark with record count
- Failure: ❌ Red X with error message
- Click "Clear Log" to reset the log

## File Format Requirements

### VP Files

**CSV Format:**
```csv
Line,Point,Date,Time,Peak Force (lbf),Peak Frequency (Hz),...
1000,101,2025-11-11,08:30:15,75.5,12.8,...
```

**Fixed-Width Format:**
```
Line  Point  Date        Time      Force   Freq   ...
1000  101    2025-11-11  08:30:15  75.5    12.8   ...
```

**Auto-Detection**: Parser automatically detects CSV vs fixed-width format

**Required Fields**:
- Line, Point, Date, Time
- Peak Force, Peak Frequency, Peak Phase
- Distance, TPD, Stacking, Fold

### VAPS Files

**CSV Format:**
```csv
Line,Station,Date,Time,TBX,TBY,...
1000,101,2025-11-11,08:30:15,0.5,0.3,...
```

**Required Fields**:
- Line, Station, Date, Time
- TBX, TBY (tilt angles)
- Additional auxiliary parameters

### Node Quantum Files

**CSV Format:**
```csv
Line,Station,Date,Time,Tilt_X,Tilt_Y,Frequency,Resistance,...
2000,201,2025-11-11,10:15:30,0.2,0.3,8.5,1500,...
```

**Required Fields**:
- Line, Station, Date, Time
- Tilt_X, Tilt_Y (degrees)
- Frequency (Hz)
- Resistance (Ohms)
- Noise, SNR (optional)

### SPS Files

**Standard SPS Format:**
```
H 00 00 25BB Survey Name
R 1000 101 2345678.12 789012.34 500.0
S 2000 201 2345678.12 789012.34 500.0
X 1000 2000 101 201 1
```

**Record Types**:
- **H** - Header
- **R** - Receiver points
- **S** - Source points  
- **X** - Relationship records

**Coordinate System**: EPSG:3440 (NAD83 Texas North Central)

## QC Validation

### VP QC Rules
Data is automatically validated against thresholds:
- **Peak Force**: 60-100 lbf (PASS), else FAIL
- **Phase**: 0-15° (PASS), else FAIL
- **Distance**: < 10 meters (PASS), else FAIL

### Node QC Rules
- **Tilt**: < 3° (PASS), else FAIL
- **Frequency**: 8-10 Hz (PASS), else FAIL
- **Resistance**: 1000-3000 Ohms (PASS), else FAIL

QC status is automatically calculated and stored.

## Import Examples

### Example 1: Import VP Data

```
Settings:
- File Type: VP
- Production Date: 2025-11-11
- Project Name: 25BB
- File: vp_data_20251111.csv

Result:
✅ vp_data_20251111.csv: 1,245 records imported
```

### Example 2: Import Node Data

```
Settings:
- File Type: Node Quantum
- Production Date: 2025-11-11
- Project Name: 25BB
- File: node_qc_20251111.csv

Result:
✅ node_qc_20251111.csv: 856 records imported
```

### Example 3: Import SPS Geometry

```
Settings:
- File Type: SPS
- Project Name: 25BB
- File: survey_25bb.sps

Result:
✅ survey_25bb.sps: 3,450 records imported
(No date required for SPS files)
```

## Troubleshooting

### Error: "No file selected"
- **Cause**: Clicked "Start Import" without selecting a file
- **Solution**: Select a file first, then click Start Import

### Error: "Unknown file type"
- **Cause**: File type not selected
- **Solution**: Choose file type from dropdown before uploading

### Error: "Invalid date format"
- **Cause**: Production date format incorrect
- **Solution**: Use date picker or format as YYYY-MM-DD

### Error: "File parsing failed"
- **Cause**: File format doesn't match expected structure
- **Solution**: 
  - Verify file type selection matches actual file
  - Check file has required columns
  - Ensure CSV uses comma separators
  - Verify date/time formats

### Error: "Database error"
- **Cause**: Database not initialized or locked
- **Solution**:
  - Ensure database exists: `python -m SeimicDataQCQA.database.init_db`
  - Close other applications accessing the database

## File Size Limits

- **Maximum**: 100 MB per file
- **Recommended**: < 50 MB for faster processing
- **Large Files**: Split into daily or hourly batches

## Batch Import Tips

### Process Multiple Files
1. Import files one at a time
2. Use consistent project name across files
3. Set correct production date for each file
4. Monitor import log for errors

### Daily Workflow
```
Morning:
1. Import yesterday's VP data
2. Import yesterday's Node data
3. Import updated VAPS data
4. Check Dashboard for QC summary

Weekly:
1. Import updated SPS geometry
2. Review cumulative statistics
```

## Data Organization

### By Date
- VP and Node data organized by production_date
- Use Dashboard to select dates
- View data for specific dates in Data tab

### By Project
- All data tagged with project_name
- Filter by project in future versions
- Compare multiple projects

## Next Steps After Import

1. **View Dashboard**
   - Check total records imported
   - Review pass/fail statistics
   - Monitor QC rates

2. **Browse Data**
   - Navigate to Data tab
   - Select production date
   - Filter by QC status
   - Review individual records

3. **Generate Plots** (Phase 4 - Coming Soon)
   - VP attribute plots
   - Node distribution maps
   - QC timeline charts

## Support

For issues or questions:
- Check import log for error details
- Verify file format matches examples above
- Ensure database is initialized
- Review configuration in `config/seis_config.json`

## Configuration File

Location: `config/seis_config.json`

Contains:
- QC thresholds for VP and Node data
- Coordinate system settings
- Default project parameters

Modify this file to adjust QC validation rules.
