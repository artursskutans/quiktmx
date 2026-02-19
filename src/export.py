"""
Export functionality for TMX entries
Export to XLSX and CSV formats
"""
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
import csv
from typing import List
from src.models import TMEntry


def export_to_xlsx(entries: List[TMEntry], filepath: str):
    """
    Export entries to XLSX format
    Creates a spreadsheet with one row per target translation
    Format: Entry ID, Source Lang, Source Text, Target Lang, Target Text
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Translation Entries"
    
    # Header style
    header_fill = PatternFill(start_color="0e639c", end_color="0e639c", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    
    # Create headers
    headers = ["Entry ID", "Source Language", "Source Text", "Target Language", "Target Text"]
    
    # Write headers
    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    
    # Write data rows (one row per target translation)
    row_idx = 2
    for entry in entries:
        if entry.target_tuvs:
            # One row per target translation
            for target_tuv in entry.target_tuvs:
                ws.cell(row=row_idx, column=1, value=entry.tu_id)
                ws.cell(row=row_idx, column=2, value=entry.source_tuv.lang)
                ws.cell(row=row_idx, column=3, value=entry.source_tuv.text)
                ws.cell(row=row_idx, column=4, value=target_tuv.lang)
                ws.cell(row=row_idx, column=5, value=target_tuv.text)
                row_idx += 1
        else:
            # Entry with no targets - still show source
            ws.cell(row=row_idx, column=1, value=entry.tu_id)
            ws.cell(row=row_idx, column=2, value=entry.source_tuv.lang)
            ws.cell(row=row_idx, column=3, value=entry.source_tuv.text)
            ws.cell(row=row_idx, column=4, value="")
            ws.cell(row=row_idx, column=5, value="")
            row_idx += 1
    
    # Auto-adjust column widths
    for col_idx in range(1, len(headers) + 1):
        max_length = len(str(headers[col_idx - 1]))
        for row_idx in range(2, ws.max_row + 1):
            cell_value = ws.cell(row=row_idx, column=col_idx).value
            if cell_value:
                max_length = max(max_length, len(str(cell_value)))
        ws.column_dimensions[openpyxl.utils.get_column_letter(col_idx)].width = min(max_length + 2, 50)
    
    # Freeze header row
    ws.freeze_panes = "A2"
    
    wb.save(filepath)


def export_to_csv(entries: List[TMEntry], filepath: str):
    """
    Export entries to CSV format
    Creates a CSV file with one row per target translation
    Format: Entry ID, Source Lang, Source Text, Target Lang, Target Text
    """
    headers = ["Entry ID", "Source Language", "Source Text", "Target Language", "Target Text"]
    
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        
        # Write headers
        writer.writerow(headers)
        
        # Write data rows (one row per target translation)
        for entry in entries:
            if entry.target_tuvs:
                # One row per target translation
                for target_tuv in entry.target_tuvs:
                    row = [
                        entry.tu_id,
                        entry.source_tuv.lang,
                        entry.source_tuv.text,
                        target_tuv.lang,
                        target_tuv.text
                    ]
                    writer.writerow(row)
            else:
                # Entry with no targets - still show source
                row = [
                    entry.tu_id,
                    entry.source_tuv.lang,
                    entry.source_tuv.text,
                    "",
                    ""
                ]
                writer.writerow(row)
