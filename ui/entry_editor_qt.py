"""
Entry Editor Widget - PyQt6 version
Visual editor for editing TM entries
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QTextEdit, QPushButton, QScrollArea, QGroupBox, QFormLayout,
    QMessageBox, QDateTimeEdit
)
from PyQt6.QtCore import Qt, QDateTime, pyqtSignal
from PyQt6.QtGui import QFont
from typing import Optional
from src.models import TMEntry, TUV
from utils.date_utils import parse_creation_date, format_creation_date


class TUVEditorWidget(QWidget):
    """Widget for editing a single TUV"""
    
    delete_requested = pyqtSignal()  # Signal for delete request
    
    def __init__(self, tuv: TUV, is_source: bool = False, parent=None):
        super().__init__(parent)
        self.tuv = tuv
        self.is_source = is_source
        
        self._create_ui()
        self._load_tuv_data()
    
    def _create_ui(self):
        """Create UI for TUV editor"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Header with language code
        header_layout = QHBoxLayout()
        lang_label = QLabel("Language:" if not self.is_source else "Source Language:")
        self.lang_input = QLineEdit()
        self.lang_input.setPlaceholderText("e.g., en, zh-cn")
        header_layout.addWidget(lang_label)
        header_layout.addWidget(self.lang_input)
        
        if not self.is_source:
            delete_btn = QPushButton("Delete")
            delete_btn.clicked.connect(self._on_delete)
            header_layout.addWidget(delete_btn)
        
        layout.addLayout(header_layout)
        
        # Text editor
        text_label = QLabel("Text:")
        self.text_edit = QTextEdit()
        self.text_edit.setMinimumHeight(100)
        layout.addWidget(text_label)
        layout.addWidget(self.text_edit)
        
        # Metadata (for target TUVs)
        if not self.is_source:
            metadata_layout = QFormLayout()
            
            self.creationid_input = QLineEdit()
            self.creationid_input.setPlaceholderText("Creator ID")
            metadata_layout.addRow("Creator ID:", self.creationid_input)
            
            self.creationdate_input = QLineEdit()
            self.creationdate_input.setPlaceholderText("YYYYMMDDTHHMMSSZ or YYYYMMDD")
            metadata_layout.addRow("Creation Date:", self.creationdate_input)
            
            layout.addLayout(metadata_layout)
    
    def _load_tuv_data(self):
        """Load TUV data into UI"""
        self.lang_input.setText(self.tuv.lang)
        self.text_edit.setPlainText(self.tuv.text)
        
        if not self.is_source:
            if self.tuv.creationid:
                self.creationid_input.setText(self.tuv.creationid)
            if self.tuv.creationdate:
                self.creationdate_input.setText(self.tuv.creationdate)
    
    def get_tuv(self) -> TUV:
        """Get updated TUV from UI"""
        self.tuv.lang = self.lang_input.text().strip()
        self.tuv.text = self.text_edit.toPlainText()
        
        if not self.is_source:
            self.tuv.creationid = self.creationid_input.text().strip() or None
            self.tuv.creationdate = self.creationdate_input.text().strip() or None
        
        return self.tuv
    
    def _on_delete(self):
        """Handle delete button click"""
        self.delete_requested.emit()


class EntryEditorWidget(QWidget):
    """Main entry editor widget"""
    
    # Signal emitted when entry is saved
    entry_saved = pyqtSignal(TMEntry)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_entry: Optional[TMEntry] = None
        self.tuv_widgets = []
        
        self._create_ui()
    
    def _create_ui(self):
        """Create UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Title
        title = QLabel("Entry Editor")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Scroll area for content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumWidth(400)
        
        content_widget = QWidget()
        self.content_layout = QVBoxLayout(content_widget)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        
        scroll.setWidget(content_widget)
        layout.addWidget(scroll)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self._on_cancel)
        button_layout.addWidget(self.cancel_btn)
        
        self.save_btn = QPushButton("Save Changes")
        self.save_btn.clicked.connect(self._on_save)
        button_layout.addWidget(self.save_btn)
        
        layout.addLayout(button_layout)
        
        # Initially hide
        self.setVisible(False)
    
    def load_entry(self, entry: TMEntry):
        """Load an entry for editing"""
        self.current_entry = entry
        
        # Clear existing widgets
        self._clear_widgets()
        
        # Source TUV
        source_group = QGroupBox("Source Translation")
        source_layout = QVBoxLayout(source_group)
        source_tuv_widget = TUVEditorWidget(entry.source_tuv, is_source=True)
        source_layout.addWidget(source_tuv_widget)
        self.content_layout.addWidget(source_group)
        self.tuv_widgets.append(source_tuv_widget)
        
        # Target TUVs
        if entry.target_tuvs:
            target_group = QGroupBox("Target Translations")
            target_layout = QVBoxLayout(target_group)
            
            for tuv in entry.target_tuvs:
                tuv_widget = TUVEditorWidget(tuv, is_source=False)
                tuv_widget.delete_requested.connect(lambda checked=False, tw=tuv_widget: self._delete_tuv_widget(tw))
                target_layout.addWidget(tuv_widget)
                self.tuv_widgets.append(tuv_widget)
            
            # Add new target button
            add_target_btn = QPushButton("+ Add Target Translation")
            add_target_btn.clicked.connect(self._add_target_tuv)
            target_layout.addWidget(add_target_btn)
            
            self.content_layout.addWidget(target_group)
        else:
            # No targets yet
            add_first_btn = QPushButton("+ Add First Target Translation")
            add_first_btn.clicked.connect(self._add_target_tuv)
            self.content_layout.addWidget(add_first_btn)
        
        self.content_layout.addStretch()
        
        # Show editor
        self.setVisible(True)
    
    def _clear_widgets(self):
        """Clear all TUV widgets"""
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.tuv_widgets.clear()
    
    def _add_target_tuv(self):
        """Add a new target TUV"""
        new_tuv = TUV(lang="", text="")
        self.current_entry.target_tuvs.append(new_tuv)
        
        # Reload to show new TUV
        self.load_entry(self.current_entry)
    
    def _delete_tuv_widget(self, widget: TUVEditorWidget):
        """Delete a TUV widget"""
        if widget in self.tuv_widgets:
            # Find corresponding TUV
            for tuv in self.current_entry.target_tuvs:
                if widget.tuv == tuv:
                    self.current_entry.target_tuvs.remove(tuv)
                    break
            
            # Reload
            self.load_entry(self.current_entry)
    
    def _on_save(self):
        """Save changes"""
        if not self.current_entry:
            return
        
        # Validate
        if not self.tuv_widgets:
            QMessageBox.warning(self, "Validation", "Entry must have at least a source translation")
            return
        
        source_widget = self.tuv_widgets[0]
        if not source_widget.lang_input.text().strip():
            QMessageBox.warning(self, "Validation", "Source language code is required")
            return
        
        # Update TUVs from widgets
        self.current_entry.source_tuv = self.tuv_widgets[0].get_tuv()
        
        # Update target TUVs
        self.current_entry.target_tuvs = []
        for widget in self.tuv_widgets[1:]:  # Skip source widget
            tuv = widget.get_tuv()
            if tuv.lang.strip():  # Only add if language is set
                self.current_entry.target_tuvs.append(tuv)
        
        # Emit signal
        self.entry_saved.emit(self.current_entry)
    
    def _on_cancel(self):
        """Cancel editing"""
        self.setVisible(False)
        self.current_entry = None
