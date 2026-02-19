# quikTMX

A modern desktop application for viewing, editing, and managing TMX (Translation Memory eXchange) files. Built with PyQt6, featuring a clean, component-based UI for efficient translation memory management.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![PyQt6](https://img.shields.io/badge/PyQt6-6.6+-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## Features

### 📝 Entry Management
- **Component-based Editor**: Modern side-by-side editing interface for source and target translations
- **Inline Editing**: Double-click any entry to edit directly in place
- **Multiple Targets**: View and edit multiple target language translations per entry
- **Metadata Display**: See creation date/time (UTC) and creator ID for each entry

### 🔍 Search & Filter
- **Real-time Search**: Instant filtering as you type
- **Advanced Search Options**:
  - Case-sensitive matching
  - Exact word matching
  - Regular expression support (with case-sensitive option)
- **Find & Replace**: Powerful search and replace with regex support
- **Multi-criteria Filtering**:
  - Filter by creator ID (multi-select)
  - Filter by date range with time precision (UTC)
  - Filter by source language code (multi-select)
  - Filter by target language code (multi-select)

### 🗑️ Bulk Operations
- Delete filtered entries
- Change language codes for filtered entries
- Apply changes to multiple entries at once

### 📊 Export
- **Export Formats**: XLSX and CSV
- **Export Options**:
  - Export all entries
  - Export filtered entries only
- **Export Format**: One row per target translation with separate "Target Language" and "Target Text" columns

### ⚡ Performance
- **Background Loading**: Large files load without freezing the UI
- **Pagination**: Efficient handling of files with tens or hundreds of thousands of entries
- **Progress Indicators**: Visual feedback during file operations

## Requirements

- Python 3.8 or higher
- macOS, Windows, or Linux

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/tmx-editor.git
cd tmx-editor
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Desktop Application

Run the GUI application:

```bash
python3 main_qt.py
```

### Command-Line Script

For quick command-line filtering and cleaning of TMX files, use `clean_tmx.py`:

#### Interactive Mode

```bash
python3 clean_tmx.py
```

The script will prompt you for:
- Input TMX file path
- Output TMX file path
- Creation ID filter (optional)
- Creation date filter (optional)

#### Command-Line Mode

```bash
# Filter by creation ID
python3 clean_tmx.py input.tmx output.tmx --creationid "user123"

# Filter by creation date (entries created after this date)
python3 clean_tmx.py input.tmx output.tmx --creationdate "20240917T112809Z"

# Filter by both creation ID and date (AND logic)
python3 clean_tmx.py input.tmx output.tmx --creationid "user123" --creationdate "20240917T112809Z"
```

**Date Format**: `YYYYMMDDTHHMMSSZ` (e.g., `20240917T112809Z`) or `YYYYMMDD` (e.g., `20240917`)

**Note**: At least one filter (`--creationid` or `--creationdate`) must be provided.

### Basic Workflow

1. **Open a TMX file**: Use `File > Open` or drag and drop a `.tmx` file
2. **Browse entries**: Use Previous/Next buttons to navigate through pages
3. **Search**: Type in the search bar to filter entries in real-time
4. **Filter**: Use the filter panel to apply multiple criteria
5. **Edit**: Double-click any entry to edit inline
6. **Find & Replace**: Click "Find & Replace" button for advanced search/replace
7. **Export**: Use `File > Export` to save filtered or all entries to XLSX/CSV
8. **Save**: Use `File > Save` or `File > Save As` to save changes back to TMX

### Search Features

#### Text Search
- Type in the search bar for instant filtering
- Toggle **Case Sensitive** (Aa) for exact case matching
- Toggle **Exact Match** for whole-word matching
- Toggle **Regex** (.*) for regular expression patterns

#### Regex Examples
- `\b[A-Z]{2,}\b` - Find all-caps words (2+ letters) - **enable case-sensitive**
- `\d+` - Find numbers
- `^Hello` - Find lines starting with "Hello"
- `\.(png|jpg)$` - Find file extensions

**Note**: When using regex patterns that specify case (like `[A-Z]`), enable the case-sensitive toggle to get accurate results.

#### Find & Replace
- Click "Find & Replace" button in the toolbar
- Enter search pattern (supports regex)
- Enter replacement text
- Choose scope: Current entry, All entries, or Filtered entries
- Preview matches before replacing

### Filtering

The filter panel allows you to combine multiple criteria:

1. **Creator Filter**: Select one or more creator IDs
2. **Date Range Filter**: 
   - Enable "Use date filter"
   - Set start date/time (UTC)
   - Set end date/time (UTC)
3. **Source Language**: Select one or more source language codes
4. **Target Language**: Select one or more target language codes

All filters work together (AND logic) - entries must match all active filters.

### Export Options

#### Export All Entries
- `File > Export All to XLSX` - Export all entries to Excel
- `File > Export All to CSV` - Export all entries to CSV

#### Export Filtered Entries
- `File > Export Filtered to XLSX` - Export only filtered entries to Excel
- `File > Export Filtered to CSV` - Export only filtered entries to CSV

**Export Format**: Each row represents one target translation:
- Source Language
- Source Text
- Target Language
- Target Text
- Creation Date
- Creator ID

## Keyboard Shortcuts

- `Ctrl+O` / `Cmd+O` - Open file
- `Ctrl+S` / `Cmd+S` - Save file
- `Ctrl+F` / `Cmd+F` - Focus search bar
- `Ctrl+H` / `Cmd+H` - Find & Replace dialog
- `Ctrl+E` / `Cmd+E` - Export dialog

## Project Structure

```
tmx-editor/
├── main_qt.py              # Desktop application entry point
├── clean_tmx.py            # Command-line TMX cleaning script
├── requirements.txt         # Python dependencies
├── README.md               # This file
├── src/
│   ├── models.py           # Data models (TMEntry, TUV)
│   ├── tmx_parser.py       # TMX file parsing and saving
│   └── export.py           # Export to XLSX/CSV
├── ui/
│   ├── main_window_qt.py   # Main application window
│   ├── entry_component_qt.py  # Entry display component
│   ├── filter_panel_qt.py  # Filter panel widget
│   ├── find_replace_qt.py  # Find/Replace dialogs
│   └── entry_editor_qt.py  # Entry editor (legacy)
└── utils/
    └── date_utils.py       # Date parsing utilities
```

## Development

### Running from Source

```bash
python3 main_qt.py
```


## Technical Details

- **Framework**: PyQt6
- **Python Version**: 3.8+
- **Threading**: Background file loading using QThread
- **XML Parsing**: xml.etree.ElementTree
- **Export Libraries**: openpyxl (XLSX), csv (CSV)

## Known Issues

- Large files (>100k entries) may take a moment to load - progress dialog will show status
- macOS font warnings are suppressed (does not affect functionality)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License - see LICENSE file for details

## Acknowledgments

- Built with [PyQt6](https://www.riverbankcomputing.com/software/pyqt/)
- Inspired by modern translation management systems like Lokalise
