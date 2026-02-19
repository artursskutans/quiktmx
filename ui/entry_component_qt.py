"""
Entry Component Widget - Modern component-based entry display
Similar to Lokalise TMS UI
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QTextEdit, QPushButton, QCheckBox, QFrame, QScrollArea
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QPalette, QColor
from typing import List, Optional
from datetime import datetime
from src.models import TMEntry, TUV
from utils.date_utils import parse_creation_date


class EntryComponent(QFrame):
    """Single entry component with side-by-side source/target editing"""
    
    entry_updated = pyqtSignal(TMEntry)  # Emitted when entry is updated
    
    def __init__(self, entry: TMEntry, parent=None):
        super().__init__(parent)
        self.entry = entry
        self.is_editing = False
        
        self.setFrameShape(QFrame.Shape.Box)
        self.setFrameShadow(QFrame.Shadow.Raised)
        self.setLineWidth(1)
        self.setStyleSheet("""
            EntryComponent {
                background-color: #323232;
                border: 1px solid #404040;
                border-radius: 6px;
                margin: 4px;
            }
            EntryComponent:hover {
                border: 1px solid #0e639c;
            }
        """)
        
        self._create_ui()
        self._load_entry_data()
    
    def _create_ui(self):
        """Create UI layout"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        
        # Header with language badges and metadata
        header_layout = QHBoxLayout()
        
        # Source language badge
        source_lang_badge = QLabel(self.entry.source_tuv.lang)
        source_lang_badge.setStyleSheet("""
            QLabel {
                background-color: #0e639c;
                color: white;
                padding: 4px 8px;
                border-radius: 4px;
                font-size: 11px;
                font-weight: bold;
            }
        """)
        header_layout.addWidget(source_lang_badge)
        
        # Arrow
        arrow_label = QLabel("→")
        arrow_label.setStyleSheet("color: #808080; font-size: 14px;")
        header_layout.addWidget(arrow_label)
        
        # Target language badges
        if self.entry.target_tuvs:
            for tuv in self.entry.target_tuvs:
                target_lang_badge = QLabel(tuv.lang)
                target_lang_badge.setStyleSheet("""
                    QLabel {
                        background-color: #404040;
                        color: #e0e0e0;
                        padding: 4px 8px;
                        border-radius: 4px;
                        font-size: 11px;
                        font-weight: bold;
                    }
                """)
                header_layout.addWidget(target_lang_badge)
        else:
            no_target_label = QLabel("No target")
            no_target_label.setStyleSheet("color: #808080; font-style: italic;")
            header_layout.addWidget(no_target_label)
        
        header_layout.addStretch()
        
        # Metadata (creation date/time and creator)
        metadata_widget = QWidget()
        metadata_layout = QVBoxLayout(metadata_widget)
        metadata_layout.setContentsMargins(0, 0, 0, 0)
        metadata_layout.setSpacing(2)
        
        # Get creation metadata from first TUV with metadata
        creation_date_str = ""
        creation_id_str = ""
        for tuv in self.entry.get_all_tuvs():
            if tuv.creationdate:
                creation_date_str = self._format_creation_date(tuv.creationdate)
            if tuv.creationid:
                creation_id_str = tuv.creationid
            if creation_date_str and creation_id_str:
                break
        
        if creation_date_str:
            date_label = QLabel(f"Created: {creation_date_str}")
            date_label.setStyleSheet("color: #808080; font-size: 9px;")
            metadata_layout.addWidget(date_label)
        
        if creation_id_str:
            creator_label = QLabel(f"Creator: {creation_id_str}")
            creator_label.setStyleSheet("color: #808080; font-size: 9px;")
            metadata_layout.addWidget(creator_label)
        
        header_layout.addWidget(metadata_widget)
        layout.addLayout(header_layout)
        
        # Source and Target sections (side by side)
        content_layout = QHBoxLayout()
        content_layout.setSpacing(16)
        
        # Source section
        source_section = QWidget()
        source_layout = QVBoxLayout(source_section)
        source_layout.setContentsMargins(0, 0, 0, 0)
        
        source_label = QLabel(f"Source ({self.entry.source_tuv.lang})")
        source_label.setStyleSheet("color: #808080; font-size: 10px; font-weight: bold; text-transform: uppercase;")
        source_layout.addWidget(source_label)
        
        self.source_text = QTextEdit()
        self.source_text.setReadOnly(True)
        self.source_text.setMinimumHeight(60)
        self.source_text.setMaximumHeight(120)
        self.source_text.setStyleSheet("""
            QTextEdit {
                background-color: #2b2b2b;
                border: 1px solid #404040;
                border-radius: 4px;
                padding: 8px;
                color: #e0e0e0;
                font-size: 13px;
            }
            QTextEdit:focus {
                border: 2px solid #0e639c;
                background-color: #252526;
            }
        """)
        self.source_text.mouseDoubleClickEvent = lambda e: self._start_editing()
        source_layout.addWidget(self.source_text)
        
        content_layout.addWidget(source_section, 1)
        
        # Target section(s) - show actual target values
        targets_widget = QWidget()
        targets_layout = QVBoxLayout(targets_widget)
        targets_layout.setContentsMargins(0, 0, 0, 0)
        targets_layout.setSpacing(12)
        
        self.target_texts = []
        if self.entry.target_tuvs:
            for tuv in self.entry.target_tuvs:
                target_section = QWidget()
                target_layout = QVBoxLayout(target_section)
                target_layout.setContentsMargins(0, 0, 0, 0)
                
                target_label = QLabel(f"Target ({tuv.lang})")
                target_label.setStyleSheet("color: #808080; font-size: 10px; font-weight: bold; text-transform: uppercase;")
                target_layout.addWidget(target_label)
                
                target_text = QTextEdit()
                target_text.setReadOnly(True)
                target_text.setMinimumHeight(60)
                target_text.setMaximumHeight(120)
                target_text.setStyleSheet("""
                    QTextEdit {
                        background-color: #2b2b2b;
                        border: 1px solid #404040;
                        border-radius: 4px;
                        padding: 8px;
                        color: #e0e0e0;
                        font-size: 13px;
                    }
                    QTextEdit:focus {
                        border: 2px solid #0e639c;
                        background-color: #252526;
                    }
                """)
                target_text.mouseDoubleClickEvent = lambda e: self._start_editing()
                target_text.setPlainText(tuv.text)  # Show actual target value
                target_layout.addWidget(target_text)
                self.target_texts.append((target_text, tuv))
                
                targets_layout.addWidget(target_section)
        else:
            # No targets - show placeholder
            no_target_label = QLabel("No target translation")
            no_target_label.setStyleSheet("color: #808080; font-style: italic; padding: 20px;")
            targets_layout.addWidget(no_target_label)
        
        content_layout.addWidget(targets_widget, 1)
        layout.addLayout(content_layout)
        
        # Edit controls (hidden by default)
        self.edit_controls = QWidget()
        edit_layout = QHBoxLayout(self.edit_controls)
        edit_layout.setContentsMargins(0, 0, 0, 0)
        
        self.save_btn = QPushButton("Save")
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e639c;
                color: white;
                padding: 6px 12px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #1177bb;
            }
        """)
        self.save_btn.clicked.connect(self._save_changes)
        
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #404040;
                color: #e0e0e0;
                padding: 6px 12px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #505050;
            }
        """)
        self.cancel_btn.clicked.connect(self._cancel_editing)
        
        edit_layout.addStretch()
        edit_layout.addWidget(self.cancel_btn)
        edit_layout.addWidget(self.save_btn)
        
        self.edit_controls.setVisible(False)
        layout.addWidget(self.edit_controls)
    
    def _load_entry_data(self):
        """Load entry data into display"""
        self.source_text.setPlainText(self.entry.source_tuv.text)
        
        for target_text, tuv in self.target_texts:
            target_text.setPlainText(tuv.text)
    
    def _start_editing(self):
        """Start inline editing"""
        if self.is_editing:
            return
        
        self.is_editing = True
        
        # Make text fields editable
        self.source_text.setReadOnly(False)
        for target_text, _ in self.target_texts:
            target_text.setReadOnly(False)
        
        # Show edit controls
        self.edit_controls.setVisible(True)
        
        # Focus on source
        self.source_text.setFocus()
    
    def _save_changes(self):
        """Save changes"""
        # Update source
        self.entry.source_tuv.text = self.source_text.toPlainText()
        
        # Update targets
        for target_text, tuv in self.target_texts:
            tuv.text = target_text.toPlainText()
        
        # Make read-only again
        self.source_text.setReadOnly(True)
        for target_text, _ in self.target_texts:
            target_text.setReadOnly(True)
        
        self.is_editing = False
        self.edit_controls.setVisible(False)
        
        # Emit signal
        self.entry_updated.emit(self.entry)
    
    def _cancel_editing(self):
        """Cancel editing and revert"""
        # Reload original data
        self._load_entry_data()
        
        # Make read-only again
        self.source_text.setReadOnly(True)
        for target_text, _ in self.target_texts:
            target_text.setReadOnly(True)
        
        self.is_editing = False
        self.edit_controls.setVisible(False)
    
    def _format_creation_date(self, date_str: str) -> str:
        """Format creation date for display"""
        dt = parse_creation_date(date_str)
        if dt:
            # Format as: YYYY-MM-DD HH:MM:SS UTC
            return dt.strftime("%Y-%m-%d %H:%M:%S UTC")
        return date_str
    
