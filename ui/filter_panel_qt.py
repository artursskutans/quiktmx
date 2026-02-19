"""
Filter Panel Widget - PyQt6 version
Filter entries by creator, date range, and language codes
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QCheckBox, QComboBox, QDateEdit, QGroupBox,
    QScrollArea, QListWidget, QListWidgetItem, QTimeEdit
)
from PyQt6.QtCore import Qt, QDate, QDateTime, QTime, pyqtSignal
from PyQt6.QtGui import QFont
from typing import List, Set, Optional
from datetime import datetime, timezone
from src.models import TMEntry
from utils.date_utils import parse_creation_date


class FilterPanel(QWidget):
    """Filter panel widget"""
    
    filters_changed = pyqtSignal()  # Emitted when filters change
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.all_entries: List[TMEntry] = []
        
        # Filter state
        self.selected_creators: Set[str] = set()
        self.selected_source_langs: Set[str] = set()
        self.selected_target_langs: Set[str] = set()
        self.date_start: Optional[QDate] = None
        self.date_end: Optional[QDate] = None
        
        self._create_ui()
    
    def _create_ui(self):
        """Create UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(12)
        
        # Title
        title = QLabel("Filters")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Creator filter
        creator_group = QGroupBox("Creator")
        creator_layout = QVBoxLayout(creator_group)
        
        self.creator_list = QListWidget()
        self.creator_list.setMaximumHeight(120)
        self.creator_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        self.creator_list.itemSelectionChanged.connect(self._on_creator_selection_changed)
        creator_layout.addWidget(self.creator_list)
        
        select_all_creators_btn = QPushButton("Select All")
        select_all_creators_btn.clicked.connect(self._select_all_creators)
        creator_layout.addWidget(select_all_creators_btn)
        
        clear_creators_btn = QPushButton("Clear")
        clear_creators_btn.clicked.connect(self._clear_creators)
        creator_layout.addWidget(clear_creators_btn)
        
        layout.addWidget(creator_group)
        
        # Date range filter with time
        date_group = QGroupBox("Creation Date (UTC)")
        date_layout = QVBoxLayout(date_group)
        
        # Start date and time
        start_label = QLabel("From:")
        start_label.setStyleSheet("font-weight: bold;")
        date_layout.addWidget(start_label)
        
        start_date_layout = QHBoxLayout()
        self.date_start_edit = QDateEdit()
        self.date_start_edit.setCalendarPopup(True)
        self.date_start_edit.setDate(QDate.currentDate().addYears(-1))
        self.date_start_edit.dateChanged.connect(self._on_date_changed)
        start_date_layout.addWidget(QLabel("Date:"))
        start_date_layout.addWidget(self.date_start_edit)
        
        self.time_start_edit = QTimeEdit()
        self.time_start_edit.setTime(QTime(0, 0, 0))
        self.time_start_edit.setDisplayFormat("HH:mm:ss")
        self.time_start_edit.timeChanged.connect(self._on_date_changed)
        start_date_layout.addWidget(QLabel("Time:"))
        start_date_layout.addWidget(self.time_start_edit)
        date_layout.addLayout(start_date_layout)
        
        # End date and time
        end_label = QLabel("To:")
        end_label.setStyleSheet("font-weight: bold;")
        date_layout.addWidget(end_label)
        
        end_date_layout = QHBoxLayout()
        self.date_end_edit = QDateEdit()
        self.date_end_edit.setCalendarPopup(True)
        self.date_end_edit.setDate(QDate.currentDate())
        self.date_end_edit.dateChanged.connect(self._on_date_changed)
        end_date_layout.addWidget(QLabel("Date:"))
        end_date_layout.addWidget(self.date_end_edit)
        
        self.time_end_edit = QTimeEdit()
        self.time_end_edit.setTime(QTime(23, 59, 59))
        self.time_end_edit.setDisplayFormat("HH:mm:ss")
        self.time_end_edit.timeChanged.connect(self._on_date_changed)
        end_date_layout.addWidget(QLabel("Time:"))
        end_date_layout.addWidget(self.time_end_edit)
        date_layout.addLayout(end_date_layout)
        
        # UTC label
        utc_label = QLabel("All times are in UTC")
        utc_label.setStyleSheet("color: #808080; font-size: 9px; font-style: italic;")
        date_layout.addWidget(utc_label)
        
        self.use_date_filter = QCheckBox("Use date filter")
        self.use_date_filter.toggled.connect(self._on_date_changed)
        date_layout.addWidget(self.use_date_filter)
        
        layout.addWidget(date_group)
        
        # Source language filter
        source_lang_group = QGroupBox("Source Language")
        source_lang_layout = QVBoxLayout(source_lang_group)
        
        self.source_lang_list = QListWidget()
        self.source_lang_list.setMaximumHeight(100)
        self.source_lang_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        self.source_lang_list.itemSelectionChanged.connect(self._on_source_lang_selection_changed)
        source_lang_layout.addWidget(self.source_lang_list)
        
        layout.addWidget(source_lang_group)
        
        # Target language filter
        target_lang_group = QGroupBox("Target Language")
        target_lang_layout = QVBoxLayout(target_lang_group)
        
        self.target_lang_list = QListWidget()
        self.target_lang_list.setMaximumHeight(100)
        self.target_lang_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        self.target_lang_list.itemSelectionChanged.connect(self._on_target_lang_selection_changed)
        target_lang_layout.addWidget(self.target_lang_list)
        
        layout.addWidget(target_lang_group)
        
        # Apply/Clear buttons
        button_layout = QHBoxLayout()
        
        self.apply_btn = QPushButton("Apply Filters")
        self.apply_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e639c;
                color: white;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #1177bb;
            }
        """)
        self.apply_btn.clicked.connect(self._apply_filters)
        button_layout.addWidget(self.apply_btn)
        
        clear_all_btn = QPushButton("Clear All")
        clear_all_btn.clicked.connect(self._clear_all_filters)
        button_layout.addWidget(clear_all_btn)
        
        layout.addLayout(button_layout)
        
        layout.addStretch()
    
    def populate_from_entries(self, entries: List[TMEntry]):
        """Populate filter options from entries"""
        self.all_entries = entries
        
        # Extract unique values
        creators = set()
        source_langs = set()
        target_langs = set()
        
        for entry in entries:
            # Creators
            for tuv in entry.get_all_tuvs():
                if tuv.creationid:
                    creators.add(tuv.creationid)
            
            # Source language
            source_langs.add(entry.source_tuv.lang)
            
            # Target languages
            for tuv in entry.target_tuvs:
                target_langs.add(tuv.lang)
        
        # Populate creator list
        self.creator_list.clear()
        for creator in sorted(creators):
            item = QListWidgetItem(creator)
            self.creator_list.addItem(item)
        
        # Populate source language list
        self.source_lang_list.clear()
        for lang in sorted(source_langs):
            item = QListWidgetItem(lang)
            self.source_lang_list.addItem(item)
        
        # Populate target language list
        self.target_lang_list.clear()
        for lang in sorted(target_langs):
            item = QListWidgetItem(lang)
            self.target_lang_list.addItem(item)
    
    def _on_creator_selection_changed(self):
        """Handle creator selection change"""
        selected_items = self.creator_list.selectedItems()
        self.selected_creators = {item.text() for item in selected_items}
    
    def _on_source_lang_selection_changed(self):
        """Handle source language selection change"""
        selected_items = self.source_lang_list.selectedItems()
        self.selected_source_langs = {item.text() for item in selected_items}
    
    def _on_target_lang_selection_changed(self):
        """Handle target language selection change"""
        selected_items = self.target_lang_list.selectedItems()
        self.selected_target_langs = {item.text() for item in selected_items}
    
    def _on_date_changed(self):
        """Handle date filter change"""
        if self.use_date_filter.isChecked():
            # Combine date and time, convert to UTC datetime
            start_date = self.date_start_edit.date()
            start_time = self.time_start_edit.time()
            start_dt = QDateTime(start_date, start_time)
            self.date_start = start_dt.toPyDateTime().replace(tzinfo=timezone.utc)
            
            end_date = self.date_end_edit.date()
            end_time = self.time_end_edit.time()
            end_dt = QDateTime(end_date, end_time)
            self.date_end = end_dt.toPyDateTime().replace(tzinfo=timezone.utc)
        else:
            self.date_start = None
            self.date_end = None
    
    def _select_all_creators(self):
        """Select all creators"""
        self.creator_list.selectAll()
        self._on_creator_selection_changed()
    
    def _clear_creators(self):
        """Clear creator selection"""
        self.creator_list.clearSelection()
        self.selected_creators.clear()
    
    def _apply_filters(self):
        """Apply filters and emit signal"""
        self._on_creator_selection_changed()
        self._on_source_lang_selection_changed()
        self._on_target_lang_selection_changed()
        self._on_date_changed()
        self.filters_changed.emit()
    
    def _clear_all_filters(self):
        """Clear all filters"""
        self.creator_list.clearSelection()
        self.source_lang_list.clearSelection()
        self.target_lang_list.clearSelection()
        self.use_date_filter.setChecked(False)
        self.selected_creators.clear()
        self.selected_source_langs.clear()
        self.selected_target_langs.clear()
        self.date_start = None
        self.date_end = None
        self.filters_changed.emit()
    
    def filter_entries(self, entries: List[TMEntry]) -> List[TMEntry]:
        """Apply filters to entries"""
        filtered = entries
        
        # Creator filter
        if self.selected_creators:
            filtered = [
                e for e in filtered
                if any(tuv.creationid in self.selected_creators for tuv in e.get_all_tuvs())
            ]
        
        # Date filter
        if self.date_start and self.date_end:
            filtered = [
                e for e in filtered
                if self._matches_date_range(e)
            ]
        
        # Source language filter
        if self.selected_source_langs:
            filtered = [
                e for e in filtered
                if e.source_tuv.lang in self.selected_source_langs
            ]
        
        # Target language filter
        if self.selected_target_langs:
            filtered = [
                e for e in filtered
                if any(tuv.lang in self.selected_target_langs for tuv in e.target_tuvs)
            ]
        
        return filtered
    
    def _matches_date_range(self, entry: TMEntry) -> bool:
        """Check if entry matches date range (with time in UTC)"""
        if not self.date_start or not self.date_end:
            return True
        
        for tuv in entry.get_all_tuvs():
            if tuv.creationdate:
                entry_dt = parse_creation_date(tuv.creationdate)
                if entry_dt:
                    # Ensure entry datetime is UTC-aware
                    if entry_dt.tzinfo is None:
                        entry_dt = entry_dt.replace(tzinfo=timezone.utc)
                    else:
                        # Convert to UTC if it has timezone info
                        entry_dt = entry_dt.astimezone(timezone.utc)
                    
                    # Check if entry datetime is within range
                    if self.date_start <= entry_dt <= self.date_end:
                        return True
        return False
