"""
Find and Replace Dialogs - PyQt6 version
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QCheckBox, QRadioButton, QButtonGroup, QGroupBox,
    QMessageBox, QTextEdit
)
from PyQt6.QtCore import Qt
from typing import List, Callable
from src.models import TMEntry


class FindDialog(QDialog):
    """Find dialog"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Find")
        self.setModal(True)
        self.setMinimumWidth(500)
        
        self.search_text = ""
        self.case_sensitive = False
        self.whole_word = False
        self.use_regex = False
        self.search_source = True
        self.search_target = True
        
        self._create_ui()
    
    def _create_ui(self):
        """Create UI"""
        layout = QVBoxLayout(self)
        
        # Search text
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("Find:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Enter text to search...")
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)
        
        # Options
        options_group = QGroupBox("Options")
        options_layout = QVBoxLayout(options_group)
        
        self.case_sensitive_cb = QCheckBox("Case sensitive")
        options_layout.addWidget(self.case_sensitive_cb)
        
        self.whole_word_cb = QCheckBox("Match whole word")
        options_layout.addWidget(self.whole_word_cb)
        
        self.regex_cb = QCheckBox("Regular expression")
        options_layout.addWidget(self.regex_cb)
        
        layout.addWidget(options_group)
        
        # Scope
        scope_group = QGroupBox("Search in")
        scope_layout = QVBoxLayout(scope_group)
        
        self.search_source_cb = QCheckBox("Source text")
        self.search_source_cb.setChecked(True)
        scope_layout.addWidget(self.search_source_cb)
        
        self.search_target_cb = QCheckBox("Target text")
        self.search_target_cb.setChecked(True)
        scope_layout.addWidget(self.search_target_cb)
        
        layout.addWidget(scope_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.find_next_btn = QPushButton("Find Next")
        self.find_next_btn.clicked.connect(self._on_find_next)
        button_layout.addWidget(self.find_next_btn)
        
        self.find_prev_btn = QPushButton("Find Previous")
        self.find_prev_btn.clicked.connect(self._on_find_previous)
        button_layout.addWidget(self.find_prev_btn)
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
    
    def _on_find_next(self):
        """Find next match"""
        self.search_text = self.search_input.text()
        self.case_sensitive = self.case_sensitive_cb.isChecked()
        self.whole_word = self.whole_word_cb.isChecked()
        self.use_regex = self.regex_cb.isChecked()
        self.search_source = self.search_source_cb.isChecked()
        self.search_target = self.search_target_cb.isChecked()
        
        if not self.search_text:
            QMessageBox.warning(self, "Find", "Please enter text to search")
            return
        
        # Validate regex if enabled
        if self.use_regex:
            import re
            try:
                re.compile(self.search_text)
            except re.error as e:
                QMessageBox.warning(self, "Invalid Regex", f"Invalid regular expression:\n{str(e)}")
                return
        
        self.accept()
    
    def _on_find_previous(self):
        """Find previous match"""
        self._on_find_next()  # Same logic, direction handled by caller


class ReplaceDialog(QDialog):
    """Find and Replace dialog"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Find & Replace")
        self.setModal(True)
        self.setMinimumWidth(500)
        
        self.find_text = ""
        self.replace_text = ""
        self.case_sensitive = False
        self.whole_word = False
        self.use_regex = False
        self.search_source = True
        self.search_target = True
        
        self._create_ui()
    
    def _create_ui(self):
        """Create UI"""
        layout = QVBoxLayout(self)
        
        # Find text
        find_layout = QHBoxLayout()
        find_layout.addWidget(QLabel("Find:"))
        self.find_input = QLineEdit()
        self.find_input.setPlaceholderText("Enter text to find...")
        find_layout.addWidget(self.find_input)
        layout.addLayout(find_layout)
        
        # Replace text
        replace_layout = QHBoxLayout()
        replace_layout.addWidget(QLabel("Replace:"))
        self.replace_input = QLineEdit()
        self.replace_input.setPlaceholderText("Enter replacement text...")
        replace_layout.addWidget(self.replace_input)
        layout.addLayout(replace_layout)
        
        # Options
        options_group = QGroupBox("Options")
        options_layout = QVBoxLayout(options_group)
        
        self.case_sensitive_cb = QCheckBox("Case sensitive")
        options_layout.addWidget(self.case_sensitive_cb)
        
        self.whole_word_cb = QCheckBox("Match whole word")
        options_layout.addWidget(self.whole_word_cb)
        
        self.regex_cb = QCheckBox("Regular expression")
        options_layout.addWidget(self.regex_cb)
        
        layout.addWidget(options_group)
        
        # Scope
        scope_group = QGroupBox("Replace in")
        scope_layout = QVBoxLayout(scope_group)
        
        self.search_source_cb = QCheckBox("Source text")
        self.search_source_cb.setChecked(True)
        scope_layout.addWidget(self.search_source_cb)
        
        self.search_target_cb = QCheckBox("Target text")
        self.search_target_cb.setChecked(True)
        scope_layout.addWidget(self.search_target_cb)
        
        layout.addWidget(scope_group)
        
        # Preview
        self.preview_label = QLabel("")
        self.preview_label.setWordWrap(True)
        layout.addWidget(self.preview_label)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        replace_btn = QPushButton("Replace")
        replace_btn.clicked.connect(self._on_replace)
        button_layout.addWidget(replace_btn)
        
        replace_all_btn = QPushButton("Replace All")
        replace_all_btn.clicked.connect(self._on_replace_all)
        button_layout.addWidget(replace_all_btn)
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        
        # Update preview when text changes
        self.find_input.textChanged.connect(self._update_preview)
        self.replace_input.textChanged.connect(self._update_preview)
    
    def _update_preview(self):
        """Update preview of affected entries"""
        find_text = self.find_input.text()
        if not find_text:
            self.preview_label.setText("")
            return
        
        # This would need access to entries - will be updated by caller
        self.preview_label.setText(f"Will search for: '{find_text}'")
    
    def _on_replace(self):
        """Replace single occurrence"""
        self.find_text = self.find_input.text()
        self.replace_text = self.replace_input.text()
        self.case_sensitive = self.case_sensitive_cb.isChecked()
        self.whole_word = self.whole_word_cb.isChecked()
        self.use_regex = self.regex_cb.isChecked()
        self.search_source = self.search_source_cb.isChecked()
        self.search_target = self.search_target_cb.isChecked()
        
        if not self.find_text:
            QMessageBox.warning(self, "Replace", "Please enter text to find")
            return
        
        # Validate regex if enabled
        if self.use_regex:
            import re
            try:
                re.compile(self.find_text)
            except re.error as e:
                QMessageBox.warning(self, "Invalid Regex", f"Invalid regular expression:\n{str(e)}")
                return
        
        self.accept()
    
    def _on_replace_all(self):
        """Replace all occurrences"""
        self._on_replace()  # Same validation
        self.replace_all = True
