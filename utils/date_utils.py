"""
Date parsing utilities for TMX files
"""
from datetime import datetime
from typing import Optional


def parse_creation_date(date_str: str) -> Optional[datetime]:
    """
    Parse TMX creationdate format: YYYYMMDDTHHMMSSZ
    Example: 20240917T112809Z
    """
    if not date_str:
        return None
    
    try:
        return datetime.strptime(date_str, "%Y%m%dT%H%M%SZ")
    except ValueError:
        try:
            return datetime.strptime(date_str, "%Y%m%d")
        except ValueError:
            return None


def format_creation_date(dt: datetime) -> str:
    """Format datetime to TMX creationdate format"""
    return dt.strftime("%Y%m%dT%H%M%SZ")
