#!/usr/bin/env python3
"""
TMX File Cleaner
Removes translation memory entries based on creationid and creationdate filters.
"""

import xml.etree.ElementTree as ET
import argparse
from datetime import datetime
from pathlib import Path


def parse_creation_date(date_str):
    """
    Parse TMX creationdate format: YYYYMMDDTHHMMSSZ
    Example: 20240917T112809Z
    """
    try:
        return datetime.strptime(date_str, "%Y%m%dT%H%M%SZ")
    except ValueError:
        # Try without time component
        try:
            return datetime.strptime(date_str, "%Y%m%d")
        except ValueError:
            raise ValueError(f"Invalid date format: {date_str}. Expected format: YYYYMMDDTHHMMSSZ or YYYYMMDD")


def should_remove_tu(tu_element, creationid_filter=None, creationdate_filter=None):
    """
    Check if a <tu> entry should be removed based on filters.
    
    When both filters are provided, uses AND logic: removes entries where a <tuv>
    matches BOTH the creationid AND the date filter.
    
    Args:
        tu_element: XML element representing a <tu> tag
        creationid_filter: If provided, remove entries with this creationid
        creationdate_filter: If provided (datetime), remove entries created after this date
    
    Returns:
        True if the entry should be removed, False otherwise
    """
    # Check all <tuv> elements within this <tu>
    for tuv in tu_element.findall('.//tuv'):
        creationid_matches = False
        creationdate_matches = False
        
        # Check creationid filter
        if creationid_filter:
            tuv_creationid = tuv.get('creationid')
            if tuv_creationid == creationid_filter:
                creationid_matches = True
        else:
            # If no creationid filter, consider it as matching
            creationid_matches = True
        
        # Check creationdate filter
        if creationdate_filter:
            tuv_creationdate = tuv.get('creationdate')
            if tuv_creationdate:
                try:
                    entry_date = parse_creation_date(tuv_creationdate)
                    if entry_date > creationdate_filter:
                        creationdate_matches = True
                except ValueError as e:
                    print(f"Warning: Could not parse creationdate '{tuv_creationdate}': {e}")
                    continue
        else:
            # If no creationdate filter, consider it as matching
            creationdate_matches = True
        
        # If both filters match (or only one filter is provided and it matches), remove the entry
        if creationid_matches and creationdate_matches:
            return True
    
    return False


def clean_tmx(input_file, output_file, creationid=None, creationdate_str=None):
    """
    Clean a TMX file by removing entries matching the filters.
    
    Args:
        input_file: Path to input TMX file
        output_file: Path to output cleaned TMX file
        creationid: Filter by creationid (exact match)
        creationdate_str: Filter by creationdate (entries after this date will be removed)
                         Format: YYYYMMDDTHHMMSSZ or YYYYMMDD
    """
    # Parse creationdate if provided
    creationdate_filter = None
    if creationdate_str:
        creationdate_filter = parse_creation_date(creationdate_str)
        print(f"Filtering entries created after: {creationdate_filter}")
    
    if creationid:
        print(f"Filtering entries with creationid: {creationid}")
    
    # Explain filter logic
    if creationid and creationdate_filter:
        print("Filter logic: Removing entries where a <tuv> matches BOTH creationid AND date (AND logic)")
    elif creationid:
        print("Filter logic: Removing entries with matching creationid")
    elif creationdate_filter:
        print("Filter logic: Removing entries created after the specified date")
    
    # Parse the XML file
    print(f"Reading TMX file: {input_file}")
    tree = ET.parse(input_file)
    root = tree.getroot()
    
    # Find the body element
    body = root.find('.//body')
    if body is None:
        raise ValueError("TMX file does not contain a <body> element")
    
    # Count entries before filtering
    initial_count = len(body.findall('tu'))
    print(f"Found {initial_count} translation units")
    
    # Remove matching entries
    removed_count = 0
    tu_elements = body.findall('tu')
    
    for tu in tu_elements:
        if should_remove_tu(tu, creationid_filter=creationid, creationdate_filter=creationdate_filter):
            body.remove(tu)
            removed_count += 1
    
    # Count entries after filtering
    final_count = len(body.findall('tu'))
    
    print(f"Removed {removed_count} entries")
    print(f"Remaining entries: {final_count}")
    
    # Write the cleaned XML
    print(f"Writing cleaned TMX file: {output_file}")
    tree.write(output_file, encoding='utf-8', xml_declaration=True)
    print("Done!")


def main():
    parser = argparse.ArgumentParser(
        description='Clean TMX translation memory files by removing entries based on creationid and creationdate filters.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode (will prompt for inputs)
  python3 clean_tmx.py
  
  # Command-line mode
  python3 clean_tmx.py input.tmx output.tmx --creationid "redacted"
  python3 clean_tmx.py input.tmx output.tmx --creationdate "20240917T112809Z"
  python3 clean_tmx.py input.tmx output.tmx --creationid "redacted" --creationdate "20240917T112809Z"
        """
    )
    
    parser.add_argument('input_file', nargs='?', help='Path to input TMX file')
    parser.add_argument('output_file', nargs='?', help='Path to output cleaned TMX file')
    parser.add_argument('--creationid', help='Remove entries with this creationid')
    parser.add_argument('--creationdate', help='Remove entries created after this date (format: YYYYMMDDTHHMMSSZ or YYYYMMDD)')
    
    args = parser.parse_args()
    
    # Interactive mode if no arguments provided
    if not args.input_file or not args.output_file:
        print("=== TMX File Cleaner (Interactive Mode) ===\n")
        
        # Get input file
        while True:
            input_file = input("Enter path to input TMX file: ").strip()
            if Path(input_file).exists():
                break
            print(f"Error: File '{input_file}' does not exist. Please try again.")
        
        # Get output file
        output_file = input("Enter path for output cleaned TMX file: ").strip()
        if not output_file:
            print("Error: Output file path is required")
            return 1
        
        # Get filters
        print("\nEnter filters (press Enter to skip):")
        creationid = input("  Creation ID to filter (e.g., 'redacted'): ").strip() or None
        creationdate = input("  Creation date to filter (format: YYYYMMDDTHHMMSSZ or YYYYMMDD): ").strip() or None
        
        if not creationid and not creationdate:
            print("\nError: At least one filter (creationid or creationdate) must be provided")
            return 1
        
        input_file_path = input_file
        output_file_path = output_file
    else:
        # Command-line mode
        input_file_path = args.input_file
        output_file_path = args.output_file
        creationid = args.creationid
        creationdate = args.creationdate
        
        # Validate input file exists
        if not Path(input_file_path).exists():
            print(f"Error: Input file '{input_file_path}' does not exist")
            return 1
        
        # Validate that at least one filter is provided
        if not creationid and not creationdate:
            print("Error: At least one filter (--creationid or --creationdate) must be provided")
            return 1
    
    try:
        clean_tmx(
            input_file_path,
            output_file_path,
            creationid=creationid,
            creationdate_str=creationdate
        )
        return 0
    except Exception as e:
        print(f"Error: {e}")
        return 1


if __name__ == '__main__':
    exit(main())
