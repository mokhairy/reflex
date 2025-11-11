"""
Utility functions for SeismicDataQCQA.

Author: Mohamed Khairy
Date: November 11, 2025
"""

from datetime import datetime, date
from typing import Optional, Dict, Any
import pandas as pd


def format_date(d: date, format_str: str = "%Y-%m-%d") -> str:
    """Format date object to string"""
    if isinstance(d, datetime):
        return d.strftime(format_str)
    elif isinstance(d, date):
        return d.strftime(format_str)
    elif isinstance(d, str):
        return d
    return ""


def parse_date(date_str: str, format_str: str = "%Y-%m-%d") -> Optional[date]:
    """Parse string to date object"""
    try:
        return datetime.strptime(date_str, format_str).date()
    except:
        return None


def calculate_qc_status(value: float, threshold: Dict[str, Any]) -> str:
    """
    Calculate QC status based on threshold.
    
    Args:
        value: The measured value
        threshold: Dict with 'min' and 'max' keys
        
    Returns:
        'pass', 'fail', or 'unknown'
    """
    if value is None:
        return 'unknown'
    
    min_val = threshold.get('min')
    max_val = threshold.get('max')
    
    # Check minimum threshold
    if min_val is not None and value < min_val:
        return 'fail'
    
    # Check maximum threshold
    if max_val is not None and value > max_val:
        return 'fail'
    
    # If we have at least one threshold and passed, it's a pass
    if min_val is not None or max_val is not None:
        return 'pass'
    
    return 'unknown'


def calculate_vp_stats(vp_df: pd.DataFrame, thresholds: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate statistics for VP data"""
    if vp_df is None or vp_df.empty:
        return {}
    
    total = len(vp_df)
    stats = {
        'total': total,
        'attributes': {}
    }
    
    # Calculate stats for each attribute
    for attr, thresh in thresholds.items():
        if attr not in vp_df.columns:
            continue
            
        values = vp_df[attr].dropna()
        if len(values) == 0:
            continue
        
        # Count pass/fail
        passed = sum(calculate_qc_status(v, thresh) == 'pass' for v in values)
        failed = sum(calculate_qc_status(v, thresh) == 'fail' for v in values)
        
        stats['attributes'][attr] = {
            'mean': float(values.mean()),
            'min': float(values.min()),
            'max': float(values.max()),
            'passed': passed,
            'failed': failed,
            'pass_rate': (passed / len(values) * 100) if len(values) > 0 else 0,
        }
    
    # Overall pass/fail (all attributes must pass)
    if stats['attributes']:
        total_passed = min(attr_stats['passed'] for attr_stats in stats['attributes'].values())
        stats['passed'] = total_passed
        stats['failed'] = total - total_passed
        stats['pass_rate'] = (total_passed / total * 100) if total > 0 else 0
    
    return stats


def calculate_node_stats(node_df: pd.DataFrame, thresholds: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate statistics for Node data"""
    if node_df is None or node_df.empty:
        return {}
    
    total = len(node_df)
    stats = {
        'total': total,
        'attributes': {}
    }
    
    # Calculate stats for each attribute
    for attr, thresh in thresholds.items():
        if attr not in node_df.columns:
            continue
            
        values = node_df[attr].dropna()
        if len(values) == 0:
            continue
        
        # Count pass/fail
        passed = sum(calculate_qc_status(v, thresh) == 'pass' for v in values)
        failed = sum(calculate_qc_status(v, thresh) == 'fail' for v in values)
        
        stats['attributes'][attr] = {
            'mean': float(values.mean()),
            'min': float(values.min()),
            'max': float(values.max()),
            'passed': passed,
            'failed': failed,
            'pass_rate': (passed / len(values) * 100) if len(values) > 0 else 0,
        }
    
    # Overall pass/fail
    if stats['attributes']:
        total_passed = min(attr_stats['passed'] for attr_stats in stats['attributes'].values())
        stats['passed'] = total_passed
        stats['failed'] = total - total_passed
        stats['pass_rate'] = (total_passed / total * 100) if total > 0 else 0
    
    return stats


def status_message_generator():
    """Generator for rotating status messages"""
    messages = [
        "Initializing...",
        "Loading database...",
        "Fetching VP data...",
        "Fetching Node data...",
        "Calculating statistics...",
        "Generating plots...",
        "Almost ready...",
        "Complete!",
    ]
    index = 0
    while True:
        yield messages[index % len(messages)]
        index += 1
