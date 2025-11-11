"""
Configuration management.

Author: Mohamed Khairy
Date: November 11, 2025
"""

import json
from pathlib import Path
from typing import Dict, Any


def load_config(config_path: str = "config/seis_config.json") -> Dict[str, Any]:
    """Load configuration from JSON file"""
    config_file = Path(config_path)
    
    if not config_file.exists():
        print(f"Config file not found: {config_path}")
        print("Using default configuration")
        return get_default_config()
    
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
        print(f"✓ Configuration loaded from {config_path}")
        return config
    except Exception as e:
        print(f"Error loading config: {e}")
        return get_default_config()


def get_default_config() -> Dict[str, Any]:
    """Get default configuration"""
    return {
        "prefix": "25BB",
        "database": {
            "path": "data/seismic_qc.db",
            "epsg": 3440,  # Projection SRID
        },
        "general": {
            "FLEETS": 15,
            "SWEEP_TIME": 9.0,
            "PAD_DOWN_TIME": 2.5,
            "DENSE_CRITERIUM": 15.0,
        },
        "vp_thresholds": {
            "avg_phase": {"min": None, "max": 6.0},
            "peak_phase": {"min": None, "max": 12.0},
            "avg_dist": {"min": None, "max": 30.0},
            "peak_dist": {"min": None, "max": 40.0},
            "avg_force": {"min": 42.0, "max": None},
            "peak_force": {"min": 75.0, "max": None},
        },
        "node_thresholds": {
            "frequency": {"min": 9.5, "max": 10.5},
            "damping": {"min": 0.6, "max": 0.75},
            "sensitivity": {"min": 0.3, "max": 0.7},
            "resistance": {"min": None, "max": None},
            "thd": {"min": None, "max": 2.0},
            "noise": {"min": None, "max": 5.0},
            "tilt": {"min": None, "max": 15.0},
        },
        "plotting": {
            "theme": "dark",  # or "light"
            "dpi": 100,
            "figsize": [11.6, 8.7],
        }
    }


def save_config(config: Dict[str, Any], config_path: str = "config/seis_config.json"):
    """Save configuration to JSON file"""
    config_file = Path(config_path)
    config_file.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=4)
        print(f"✓ Configuration saved to {config_path}")
    except Exception as e:
        print(f"Error saving config: {e}")


def get_threshold(config: Dict[str, Any], data_type: str, attribute: str) -> Dict[str, Any]:
    """Get threshold values for a specific attribute"""
    thresholds_key = f"{data_type}_thresholds"
    if thresholds_key in config and attribute in config[thresholds_key]:
        return config[thresholds_key][attribute]
    return {"min": None, "max": None}
