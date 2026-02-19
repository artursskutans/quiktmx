"""
Main application window - PyQt6 version
"""
import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QPushButton, QLabel, QStatusBar, QMenuBar,
    QFileDialog, QMessageBox, QHeaderView, QSplitter, QTextEdit,
    QProgressDialog, QApplication, QScrollArea, QListWidget, QListWidgetItem,
    QLineEdit, QComboBox, QDialogButtonBox, QFrame, QCheckBox, QDialog
)
from PyQt6.QtCore import Qt, QSize, QThread, pyqtSignal, QUrl, QSettings
from PyQt6.QtGui import QAction, QIcon, QDragEnterEvent, QDropEvent, QFont
from typing import List, Optional
from src.tmx_parser import TMXParser
from src.models import TMEntry
from ui.find_replace_qt import FindDialog, ReplaceDialog
from ui.entry_component_qt import EntryComponent
from ui.filter_panel_qt import FilterPanel


class FileLoaderThread(QThread):
    """Thread for loading TMX files in the background"""
    progress = pyqtSignal(int, int)  # current, total
    finished = pyqtSignal(list)  # entries
    error = pyqtSignal(str)  # error message
    
    def __init__(self, file_path: str, parser: TMXParser):
        super().__init__()
        self.file_path = file_path
        self.parser = parser
    
    def run(self):
        try:
            import xml.etree.ElementTree as ET
            entries = []
            
            # Parse file
            tree = ET.parse(self.file_path)
            root = tree.getroot()
            
            # Find body element
            body = root.find('.//body')
            if body is None:
                self.error.emit("TMX file does not contain a <body> element")
                return
            
            tu_elements = body.findall('tu')
            total = len(tu_elements)
            
            # Parse entries with progress updates
            for idx, tu in enumerate(tu_elements):
                entry = self.parser._parse_tu(tu, str(idx))
                if entry:
                    entries.append(entry)
                
                # Emit progress every 100 entries or at the end
                if idx % 100 == 0 or idx == total - 1:
                    self.progress.emit(idx + 1, total)
            
            self.finished.emit(entries)
        except Exception as e:
            import traceback
            self.error.emit(f"{str(e)}\n{traceback.format_exc()}")


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.parser = TMXParser()
        self.entries: List[TMEntry] = []
        self.filtered_entries: List[TMEntry] = []
        self.current_file: Optional[str] = None
        
        # Settings for user preferences
        self.settings = QSettings("quikTMX", "quikTMX")
        
        self.setWindowTitle("quikTMX")
        self.setGeometry(100, 100, 1400, 900)
        
        # Enable drag and drop
        self.setAcceptDrops(True)
        
        # Create UI
        self._create_menu_bar()
        self._create_status_bar()
        self._create_central_widget()
        
        # Update UI
        self._update_entry_list()
    
    def _create_menu_bar(self):
        """Create menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        open_action = QAction("Open...", self)
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self._open_file)
        file_menu.addAction(open_action)
        
        save_action = QAction("Save", self)
        save_action.setShortcut("Ctrl+S")
        save_action.triggered.connect(self._save_file)
        file_menu.addAction(save_action)
        
        save_as_action = QAction("Save As...", self)
        save_as_action.setShortcut("Ctrl+Shift+S")
        save_as_action.triggered.connect(self._save_as_file)
        file_menu.addAction(save_as_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Edit menu
        edit_menu = menubar.addMenu("Edit")
        
        find_action = QAction("Find...", self)
        find_action.setShortcut("Ctrl+F")
        find_action.triggered.connect(self._show_find_dialog)
        edit_menu.addAction(find_action)
        
        replace_action = QAction("Find & Replace...", self)
        replace_action.setShortcut("Ctrl+H")
        replace_action.triggered.connect(self._show_replace_dialog)
        edit_menu.addAction(replace_action)
        
        # Tools menu
        tools_menu = menubar.addMenu("Tools")
        
        # Bulk actions
        bulk_menu = tools_menu.addMenu("Bulk Actions")
        
        bulk_delete_action = QAction("Delete Filtered Entries...", self)
        bulk_delete_action.triggered.connect(self._bulk_delete)
        bulk_menu.addAction(bulk_delete_action)
        
        bulk_change_lang_action = QAction("Change Language Codes...", self)
        bulk_change_lang_action.triggered.connect(self._bulk_change_language)
        bulk_menu.addAction(bulk_change_lang_action)
        
        tools_menu.addSeparator()
        
        # Export menu
        export_menu = tools_menu.addMenu("Export")
        
        export_all_xlsx_action = QAction("Export All to XLSX...", self)
        export_all_xlsx_action.triggered.connect(lambda: self._export_xlsx(all_entries=True))
        export_menu.addAction(export_all_xlsx_action)
        
        export_filtered_xlsx_action = QAction("Export Filtered to XLSX...", self)
        export_filtered_xlsx_action.triggered.connect(lambda: self._export_xlsx(all_entries=False))
        export_menu.addAction(export_filtered_xlsx_action)
        
        export_menu.addSeparator()
        
        export_all_csv_action = QAction("Export All to CSV...", self)
        export_all_csv_action.triggered.connect(lambda: self._export_csv(all_entries=True))
        export_menu.addAction(export_all_csv_action)
        
        export_filtered_csv_action = QAction("Export Filtered to CSV...", self)
        export_filtered_csv_action.triggered.connect(lambda: self._export_csv(all_entries=False))
        export_menu.addAction(export_filtered_csv_action)
        
        # Create toolbar
        toolbar = self.addToolBar("Main")
        toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        
        # Removed Open and Save buttons - use menu instead
        toolbar.addSeparator()
        
        # Search bar with toggles (styled like Lokalise)
        search_label = QLabel("Search:")
        toolbar.addWidget(search_label)
        
        # Search input with icon placeholder
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search...")
        self.search_input.setMaximumWidth(250)
        self.search_input.setStyleSheet("""
            QLineEdit {
                padding: 6px 8px;
                border: 1px solid #404040;
                border-radius: 4px;
                background-color: #2b2b2b;
                color: #e0e0e0;
            }
            QLineEdit:focus {
                border: 1px solid #0e639c;
            }
        """)
        self.search_input.textChanged.connect(self._on_search_text_changed)
        toolbar.addWidget(self.search_input)
        
        # Exact match toggle (shows match count)
        self.exact_match_btn = QPushButton("0")
        self.exact_match_btn.setCheckable(True)
        self.exact_match_btn.setToolTip("Exact match (whole word)")
        self.exact_match_btn.setMaximumWidth(45)
        self.exact_match_btn.setMinimumWidth(45)
        self.exact_match_btn.setStyleSheet("""
            QPushButton {
                background-color: #404040;
                color: #e0e0e0;
                border: 1px solid #505050;
                border-radius: 4px;
                padding: 4px;
                font-weight: bold;
            }
            QPushButton:checked {
                background-color: #0e639c;
                color: white;
            }
            QPushButton:hover {
                background-color: #505050;
            }
            QPushButton:checked:hover {
                background-color: #1177bb;
            }
        """)
        self.exact_match_btn.toggled.connect(self._on_search_options_changed)
        toolbar.addWidget(self.exact_match_btn)
        
        # Case sensitive toggle
        self.case_sensitive_btn = QPushButton("Aa")
        self.case_sensitive_btn.setCheckable(True)
        self.case_sensitive_btn.setToolTip("Case sensitive")
        self.case_sensitive_btn.setMaximumWidth(45)
        self.case_sensitive_btn.setMinimumWidth(45)
        self.case_sensitive_btn.setStyleSheet("""
            QPushButton {
                background-color: #404040;
                color: #e0e0e0;
                border: 1px solid #505050;
                border-radius: 4px;
                padding: 4px;
                font-weight: bold;
            }
            QPushButton:checked {
                background-color: #0e639c;
                color: white;
            }
            QPushButton:hover {
                background-color: #505050;
            }
            QPushButton:checked:hover {
                background-color: #1177bb;
            }
        """)
        self.case_sensitive_btn.toggled.connect(self._on_search_options_changed)
        toolbar.addWidget(self.case_sensitive_btn)
        
        # Regex toggle
        self.regex_btn = QPushButton(".*")
        self.regex_btn.setCheckable(True)
        self.regex_btn.setToolTip("Regular expression (enable case-sensitive for patterns like [A-Z])")
        self.regex_btn.setMaximumWidth(45)
        self.regex_btn.setMinimumWidth(45)
        self.regex_btn.setStyleSheet("""
            QPushButton {
                background-color: #404040;
                color: #e0e0e0;
                border: 1px solid #505050;
                border-radius: 4px;
                padding: 4px;
                font-weight: bold;
            }
            QPushButton:checked {
                background-color: #0e639c;
                color: white;
            }
            QPushButton:hover {
                background-color: #505050;
            }
            QPushButton:checked:hover {
                background-color: #1177bb;
            }
        """)
        self.regex_btn.toggled.connect(self._on_search_options_changed)
        toolbar.addWidget(self.regex_btn)
        
        # Find and Replace button (with icon style)
        find_replace_btn = QPushButton("Find & Replace")
        find_replace_btn.setToolTip("Open Find & Replace dialog")
        find_replace_btn.clicked.connect(self._show_replace_dialog)
        find_replace_btn.setStyleSheet("""
            QPushButton {
                background-color: #404040;
                color: #e0e0e0;
                border: 1px solid #505050;
                border-radius: 4px;
                padding: 6px 12px;
            }
            QPushButton:hover {
                background-color: #505050;
            }
        """)
        toolbar.addWidget(find_replace_btn)
    
    def _create_status_bar(self):
        """Create status bar"""
        self.statusBar().showMessage("Ready - No file loaded")
    
    def _create_central_widget(self):
        """Create central widget with splitter"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QHBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Create splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Filter panel (left)
        self.filter_panel = FilterPanel()
        self.filter_panel.setMaximumWidth(280)
        self.filter_panel.setMinimumWidth(250)
        self.filter_panel.filters_changed.connect(self._apply_filters)
        
        # Entry list (center) - component-based layout
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        self.entries_container = QWidget()
        self.entries_layout = QVBoxLayout(self.entries_container)
        self.entries_layout.setContentsMargins(8, 8, 8, 8)
        self.entries_layout.setSpacing(8)
        
        # Welcome message widget (shown when no file is loaded)
        self.welcome_widget = QWidget()
        welcome_layout = QVBoxLayout(self.welcome_widget)
        welcome_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome_layout.setSpacing(20)
        
        welcome_label = QLabel("quikTMX")
        welcome_font = QFont()
        welcome_font.setPointSize(24)
        welcome_font.setBold(True)
        welcome_label.setFont(welcome_font)
        welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome_label.setStyleSheet("color: #e0e0e0; margin-bottom: 10px;")
        welcome_layout.addWidget(welcome_label)
        
        instruction_label = QLabel(
            "Drag and drop a TMX file here to open it,\n"
            "or use File > Open from the menu bar"
        )
        instruction_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        instruction_label.setStyleSheet("color: #a0a0a0; font-size: 14px;")
        welcome_layout.addWidget(instruction_label)
        
        self.entries_layout.addWidget(self.welcome_widget)
        self.entries_layout.addStretch()
        
        scroll_area.setWidget(self.entries_container)
        
        # Pagination controls
        pagination_widget = QWidget()
        pagination_layout = QHBoxLayout(pagination_widget)
        self.page_label = QLabel("Page 1 of 1")
        self.prev_btn = QPushButton("Previous")
        self.prev_btn.setEnabled(False)
        self.next_btn = QPushButton("Next")
        self.next_btn.setEnabled(False)
        pagination_layout.addWidget(self.page_label)
        pagination_layout.addStretch()
        pagination_layout.addWidget(self.prev_btn)
        pagination_layout.addWidget(self.next_btn)
        
        self.current_page = 0
        self.page_size = 50  # Show 50 entries per page (components take more space)
        self.prev_btn.clicked.connect(self._prev_page)
        self.next_btn.clicked.connect(self._next_page)
        
        # Find/Replace state
        self.find_dialog = None
        self.replace_dialog = None
        self.current_find_index = -1
        self.find_matches = []
        self.entry_components = []  # Store component widgets
        
        # Search/filter state
        self.search_text = ""
        self.exact_match = False
        self.case_sensitive = False
        self.use_regex = False
        
        # Entry editor removed - using inline editing in components
        
        # Wrap scroll area and pagination
        list_widget = QWidget()
        list_layout = QVBoxLayout(list_widget)
        list_layout.setContentsMargins(0, 0, 0, 0)
        list_layout.addWidget(scroll_area)
        list_layout.addWidget(pagination_widget)
        
        # Add to splitter
        splitter.addWidget(self.filter_panel)
        splitter.addWidget(list_widget)
        # Remove entry editor from splitter (using inline editing instead)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        
        layout.addWidget(splitter)
    
    def _open_file(self):
        """Open file dialog"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open TMX File",
            "",
            "TMX Files (*.tmx);;All Files (*)"
        )
        
        if file_path:
            self._load_file(file_path)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """Handle drag enter event"""
        if event.mimeData().hasUrls():
            # Check if any URL is a .tmx file
            urls = event.mimeData().urls()
            for url in urls:
                file_path = url.toLocalFile()
                if file_path.lower().endswith('.tmx'):
                    event.acceptProposedAction()
                    return
        event.ignore()
    
    def dropEvent(self, event: QDropEvent):
        """Handle drop event"""
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            for url in urls:
                file_path = url.toLocalFile()
                if file_path.lower().endswith('.tmx'):
                    self._load_file(file_path)
                    event.acceptProposedAction()
                    return
        event.ignore()
    
    def _load_file(self, file_path: str):
        """Load a TMX file in background thread"""
        # Show progress dialog
        self.progress_dialog = QProgressDialog("Loading TMX file...", "Cancel", 0, 100, self)
        self.progress_dialog.setWindowModality(Qt.WindowModality.WindowModal)
        self.progress_dialog.setMinimumDuration(0)
        self.progress_dialog.setValue(0)
        
        # Create and start loader thread
        self.loader_thread = FileLoaderThread(file_path, self.parser)
        self.loader_thread.progress.connect(self._on_load_progress)
        self.loader_thread.finished.connect(lambda entries: self._on_load_finished(entries, file_path))
        self.loader_thread.error.connect(self._on_load_error)
        self.loader_thread.start()
    
    def _on_load_progress(self, current: int, total: int):
        """Update progress dialog"""
        if self.progress_dialog:
            progress = int((current / total) * 100) if total > 0 else 0
            self.progress_dialog.setValue(progress)
            self.progress_dialog.setLabelText(f"Loading TMX file... ({current:,} / {total:,} entries)")
            QApplication.processEvents()  # Keep UI responsive
    
    def _on_load_finished(self, entries: List[TMEntry], file_path: str):
        """Handle file load completion"""
        self.progress_dialog.close()
        self.entries = entries
        self.filtered_entries = entries.copy()
        self.current_file = file_path
        self.current_page = 0
        
        # Populate filter panel
        self.filter_panel.populate_from_entries(entries)
        
        # Apply current search filter if any
        self._apply_search_filter()
        
        # Update UI
        self._update_entry_list()
        self.statusBar().showMessage(f"Loaded: {os.path.basename(file_path)} ({len(self.entries):,} entries)")
        
        # Show info if file is large (unless user disabled it)
        if len(self.entries) > self.page_size:
            show_large_file_dialog = self.settings.value("show_large_file_dialog", True, type=bool)
            if show_large_file_dialog:
                self._show_large_file_dialog(len(self.entries))
    
    def _apply_filters(self):
        """Apply filters from filter panel"""
        # Start with all entries
        filtered = self.entries.copy()
        
        # Apply filter panel filters
        filtered = self.filter_panel.filter_entries(filtered)
        
        # Then apply search filter
        if self.search_text.strip():
            search_filtered = []
            for entry in filtered:
                matches = entry.find_text(
                    self.search_text,
                    case_sensitive=self.case_sensitive,
                    whole_word=self.exact_match,
                    in_source=True,
                    in_target=True
                )
                if matches:
                    search_filtered.append(entry)
            filtered = search_filtered
        
        self.filtered_entries = filtered
        self.current_page = 0
        self._update_entry_list()
        
        self.statusBar().showMessage(
            f"Showing {len(self.filtered_entries):,} of {len(self.entries):,} entries",
            3000
        )
    
    def _on_search_text_changed(self, text: str):
        """Handle search text change"""
        self.search_text = text
        self._apply_search_filter()
    
    def _on_search_options_changed(self):
        """Handle search option toggles"""
        self.use_regex = self.regex_btn.isChecked()
        self.exact_match = self.exact_match_btn.isChecked()
        self.case_sensitive = self.case_sensitive_btn.isChecked()
        
        # If regex is enabled, disable exact match (they're incompatible)
        if self.use_regex and self.exact_match:
            self.exact_match_btn.setChecked(False)
            self.exact_match = False
            self.exact_match_btn.setEnabled(False)
        elif not self.use_regex:
            self.exact_match_btn.setEnabled(True)
        
        # If exact match is enabled, disable regex
        if self.exact_match and self.use_regex:
            self.regex_btn.setChecked(False)
            self.use_regex = False
            self.regex_btn.setEnabled(False)
        elif not self.exact_match:
            self.regex_btn.setEnabled(True)
        
        self._apply_search_filter()
    
    def _apply_search_filter(self):
        """Apply search filter to entries"""
        # Start with filter panel results (or all entries)
        if hasattr(self, 'filter_panel'):
            base_filtered = self.filter_panel.filter_entries(self.entries)
        else:
            base_filtered = self.entries.copy()
        
        if not self.search_text.strip():
            # No search - use filter panel results
            self.filtered_entries = base_filtered
            self.exact_match_btn.setText("0")
        else:
            # Filter entries by search text
            filtered = []
            match_count = 0
            
            for entry in base_filtered:
                try:
                    matches = entry.find_text(
                        self.search_text,
                        case_sensitive=self.case_sensitive,
                        whole_word=self.exact_match,
                        use_regex=self.use_regex,
                        in_source=True,
                        in_target=True
                    )
                    if matches:
                        filtered.append(entry)
                        match_count += len(matches)
                except Exception as e:
                    # Invalid regex or other error - skip this entry
                    pass
            
            self.filtered_entries = filtered
            self.exact_match_btn.setText(str(match_count))
        
        # Reset to first page
        self.current_page = 0
        
        # Update display
        self._update_entry_list()
        
        # Update status
        if self.search_text.strip():
            if self.use_regex:
                # Validate regex syntax
                import re
                try:
                    flags = 0 if self.case_sensitive else re.IGNORECASE
                    re.compile(self.search_text, flags)
                    case_info = " (case-sensitive)" if self.case_sensitive else " (case-insensitive - [A-Z] matches a-z too)"
                    self.statusBar().showMessage(
                        f"Found {len(self.filtered_entries):,} matching entries (regex{case_info})",
                        3000
                    )
                except re.error as e:
                    self.statusBar().showMessage(
                        f"Invalid regex pattern: {str(e)}",
                        3000
                    )
            else:
                self.statusBar().showMessage(
                    f"Found {len(self.filtered_entries):,} matching entries",
                    2000
                )
    
    def _on_load_error(self, error_msg: str):
        """Handle file load error"""
        self.progress_dialog.close()
        QMessageBox.critical(self, "Error", f"Error loading file:\n{error_msg}")
    
    def _show_large_file_dialog(self, entry_count: int):
        """Show dialog for large files with 'Don't show again' option"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Large File")
        dialog.setModal(True)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)
        
        # Message label
        message = QLabel(
            f"Loaded {entry_count:,} entries.\n"
            f"Showing {self.page_size:,} entries per page.\n"
            f"Use Previous/Next buttons to navigate."
        )
        message.setWordWrap(True)
        layout.addWidget(message)
        
        # Checkbox for "Don't show again"
        dont_show_cb = QCheckBox("Don't show this message again")
        layout.addWidget(dont_show_cb)
        
        # Buttons
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
        button_box.accepted.connect(dialog.accept)
        layout.addWidget(button_box)
        
        # Show dialog
        dialog.exec()
        
        # Save preference if checked
        if dont_show_cb.isChecked():
            self.settings.setValue("show_large_file_dialog", False)
    
    def _update_entry_list(self):
        """Update the entry list display with component-based layout"""
        # Clear existing components (but keep welcome widget and stretch)
        items_to_remove = []
        for i in range(self.entries_layout.count()):
            item = self.entries_layout.itemAt(i)
            if item:
                widget = item.widget()
                # Keep welcome widget and stretch spacer
                if widget and widget != self.welcome_widget:
                    items_to_remove.append(i)
        
        # Remove items in reverse order to maintain indices
        for i in reversed(items_to_remove):
            item = self.entries_layout.takeAt(i)
            if item and item.widget():
                item.widget().deleteLater()
        
        self.entry_components.clear()
        
        if not self.filtered_entries:
            # Show welcome message if no file is loaded
            if not self.current_file:
                self.welcome_widget.setVisible(True)
            else:
                self.welcome_widget.setVisible(False)
            self.page_label.setText("No entries")
            self.prev_btn.setEnabled(False)
            self.next_btn.setEnabled(False)
            return
        
        # Hide welcome widget when entries are loaded
        self.welcome_widget.setVisible(False)
        
        # Calculate pagination
        total_pages = (len(self.filtered_entries) + self.page_size - 1) // self.page_size
        start_idx = self.current_page * self.page_size
        end_idx = min(start_idx + self.page_size, len(self.filtered_entries))
        page_entries = self.filtered_entries[start_idx:end_idx]
        
        # Create component for each entry
        for entry in page_entries:
            component = EntryComponent(entry)
            component.entry_updated.connect(self._on_entry_component_updated)
            self.entries_layout.insertWidget(self.entries_layout.count() - 1, component)
            self.entry_components.append(component)
        
        # Update pagination controls
        self.page_label.setText(
            f"Page {self.current_page + 1} of {total_pages} "
            f"({start_idx + 1:,}-{end_idx:,} of {len(self.filtered_entries):,} entries)"
        )
        self.prev_btn.setEnabled(self.current_page > 0)
        self.next_btn.setEnabled(self.current_page < total_pages - 1)
    
    def _on_entry_component_updated(self, entry: TMEntry):
        """Handle entry update from component"""
        # Update entry in our lists
        for idx, e in enumerate(self.entries):
            if e.tu_id == entry.tu_id:
                self.entries[idx] = entry
                break
        
        for idx, e in enumerate(self.filtered_entries):
            if e.tu_id == entry.tu_id:
                self.filtered_entries[idx] = entry
                break
        
        self.statusBar().showMessage("Entry updated", 2000)
    
    def _prev_page(self):
        """Go to previous page"""
        if self.current_page > 0:
            self.current_page -= 1
            self._update_entry_list()
    
    def _next_page(self):
        """Go to next page"""
        total_pages = (len(self.filtered_entries) + self.page_size - 1) // self.page_size
        if self.current_page < total_pages - 1:
            self.current_page += 1
            self._update_entry_list()
    
    def _edit_entry_by_entry(self, entry: TMEntry):
        """Edit entry - now handled inline by components"""
        pass  # Components handle editing inline
    
    
    def _save_file(self):
        """Save current file"""
        if not self.current_file:
            self._save_as_file()
            return
        
        try:
            self.parser.save_file(self.current_file, self.entries)
            self.statusBar().showMessage("File saved successfully", 3000)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error saving file:\n{str(e)}")
    
    def _save_as_file(self):
        """Save file with new name"""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save TMX File",
            self.current_file or "output.tmx",
            "TMX Files (*.tmx);;All Files (*)"
        )
        
        if file_path:
            try:
                self.parser.save_file(file_path, self.entries)
                self.current_file = file_path
                self.statusBar().showMessage("File saved successfully", 3000)
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error saving file:\n{str(e)}")
    
    def _show_find_dialog(self):
        """Show find dialog (kept for backward compatibility, but search bar is primary)"""
        dialog = FindDialog(self)
        if dialog.exec():
            # Set search bar values
            self.search_input.setText(dialog.search_text)
            self.case_sensitive_btn.setChecked(dialog.case_sensitive)
            self.exact_match_btn.setChecked(dialog.whole_word)
            self.regex_btn.setChecked(dialog.use_regex)
            self._apply_search_filter()
    
    def _show_replace_dialog(self):
        """Show replace dialog"""
        dialog = ReplaceDialog(self)
        if dialog.exec():
            if hasattr(dialog, 'replace_all') and dialog.replace_all:
                self._perform_replace_all(
                    dialog.find_text,
                    dialog.replace_text,
                    case_sensitive=dialog.case_sensitive,
                    whole_word=dialog.whole_word,
                    use_regex=dialog.use_regex,
                    in_source=dialog.search_source,
                    in_target=dialog.search_target
                )
            else:
                self._perform_replace(
                    dialog.find_text,
                    dialog.replace_text,
                    case_sensitive=dialog.case_sensitive,
                    whole_word=dialog.whole_word,
                    use_regex=dialog.use_regex,
                    in_source=dialog.search_source,
                    in_target=dialog.search_target
                )
    
    def _perform_find(self, search_text: str, case_sensitive: bool = False,
                     whole_word: bool = False, use_regex: bool = False,
                     in_source: bool = True, in_target: bool = True, forward: bool = True):
        """Perform find operation"""
        if not search_text:
            return
        
        # Find all matches
        matches = []
        for entry_idx, entry in enumerate(self.filtered_entries):
            try:
                entry_matches = entry.find_text(
                    search_text,
                    case_sensitive=case_sensitive,
                    whole_word=whole_word,
                    use_regex=use_regex,
                    in_source=in_source,
                    in_target=in_target
                )
                if entry_matches:
                    matches.append((entry_idx, entry))
            except Exception:
                pass
        
        if not matches:
            QMessageBox.information(self, "Find", f"No matches found for '{search_text}'")
            return
        
        # Navigate to first/last match
        if forward:
            self.current_find_index = 0
        else:
            self.current_find_index = len(matches) - 1
        
        entry_idx, entry = matches[self.current_find_index]
        
        # Calculate which page this entry is on
        page = entry_idx // self.page_size
        if page != self.current_page:
            self.current_page = page
            self._update_entry_list()
        
        # Highlight the component (scroll to it)
        component_idx = entry_idx % self.page_size
        if component_idx < len(self.entry_components):
            component = self.entry_components[component_idx]
            # Highlight component
            component.setStyleSheet("""
                EntryComponent {
                    background-color: #323232;
                    border: 2px solid #0e639c;
                    border-radius: 6px;
                    margin: 4px;
                }
            """)
            # Scroll to component - find scroll area in the layout
            for i in range(self.entries_layout.count()):
                item = self.entries_layout.itemAt(i)
                if item and item.widget() == component:
                    # Component is visible, ensure it's scrolled into view
                    scroll_area = component.parent().parent()  # Navigate up to scroll area
                    if isinstance(scroll_area, QScrollArea):
                        scroll_area.ensureWidgetVisible(component)
                    break
        
        self.statusBar().showMessage(
            f"Found {len(matches)} matches. Showing match {self.current_find_index + 1} of {len(matches)}",
            3000
        )
    
    def _perform_replace(self, find_text: str, replace_text: str,
                        case_sensitive: bool = False, whole_word: bool = False,
                        use_regex: bool = False, in_source: bool = True, in_target: bool = True):
        """Replace single occurrence"""
        # Try to replace in first visible component
        if self.entry_components:
            component = self.entry_components[0]
            entry = component.entry
            replacements = entry.replace_text(
                find_text, replace_text,
                case_sensitive=case_sensitive,
                whole_word=whole_word,
                use_regex=use_regex,
                in_source=in_source,
                in_target=in_target
            )
            if replacements > 0:
                component._load_entry_data()  # Refresh component display
                self.statusBar().showMessage(f"Replaced {replacements} occurrence(s)", 3000)
            else:
                QMessageBox.information(self, "Replace", "No match found in first entry")
        else:
            QMessageBox.information(self, "Replace", "No entries to replace in")
    
    def _perform_replace_all(self, find_text: str, replace_text: str,
                            case_sensitive: bool = False, whole_word: bool = False,
                            use_regex: bool = False, in_source: bool = True, in_target: bool = True):
        """Replace all occurrences"""
        total_replacements = 0
        affected_entries = 0
        
        for entry in self.filtered_entries:
            replacements = entry.replace_text(
                find_text, replace_text,
                case_sensitive=case_sensitive,
                whole_word=whole_word,
                use_regex=use_regex,
                in_source=in_source,
                in_target=in_target
            )
            if replacements > 0:
                total_replacements += replacements
                affected_entries += 1
        
        if total_replacements > 0:
            self._update_entry_list()
            QMessageBox.information(
                self,
                "Replace All",
                f"Replaced {total_replacements} occurrence(s) in {affected_entries} entry/entries"
            )
        else:
            QMessageBox.information(self, "Replace All", f"No matches found for '{find_text}'")
    
    def _bulk_delete(self):
        """Bulk delete filtered entries"""
        if not self.filtered_entries:
            QMessageBox.information(self, "Bulk Delete", "No entries to delete")
            return
        
        count = len(self.filtered_entries)
        reply = QMessageBox.question(
            self,
            "Bulk Delete",
            f"Are you sure you want to delete {count:,} filtered entries?\n\n"
            f"This action cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Get IDs of entries to delete
            ids_to_delete = {e.tu_id for e in self.filtered_entries}
            
            # Remove from entries list
            self.entries = [e for e in self.entries if e.tu_id not in ids_to_delete]
            
            # Update filtered entries
            self.filtered_entries = []
            
            # Refresh filter panel
            self.filter_panel.populate_from_entries(self.entries)
            
            # Update UI
            self._update_entry_list()
            
            self.statusBar().showMessage(f"Deleted {count:,} entries", 3000)
    
    def _bulk_change_language(self):
        """Bulk change language codes"""
        if not self.filtered_entries:
            QMessageBox.information(self, "Bulk Change Language", "No entries selected")
            return
        
        from PyQt6.QtWidgets import QDialog, QFormLayout, QDialogButtonBox
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Bulk Change Language Codes")
        dialog.setMinimumWidth(400)
        
        layout = QVBoxLayout(dialog)
        
        info_label = QLabel(f"This will change language codes for {len(self.filtered_entries):,} entries.")
        layout.addWidget(info_label)
        
        form_layout = QFormLayout()
        
        scope_combo = QComboBox()
        scope_combo.addItems(["Source language only", "Target language only", "Both source and target"])
        form_layout.addRow("Scope:", scope_combo)
        
        old_lang_input = QLineEdit()
        old_lang_input.setPlaceholderText("Current language code (e.g., en)")
        form_layout.addRow("Old Language Code:", old_lang_input)
        
        new_lang_input = QLineEdit()
        new_lang_input.setPlaceholderText("New language code (e.g., en-US)")
        form_layout.addRow("New Language Code:", new_lang_input)
        
        layout.addLayout(form_layout)
        
        preview_label = QLabel("")
        preview_label.setWordWrap(True)
        layout.addWidget(preview_label)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        
        def update_preview():
            old_lang = old_lang_input.text().strip()
            new_lang = new_lang_input.text().strip()
            scope = scope_combo.currentIndex()
            
            if old_lang and new_lang:
                affected = 0
                for entry in self.filtered_entries:
                    if scope == 0:  # Source only
                        if entry.source_tuv.lang == old_lang:
                            affected += 1
                    elif scope == 1:  # Target only
                        if any(tuv.lang == old_lang for tuv in entry.target_tuvs):
                            affected += 1
                    else:  # Both
                        if entry.source_tuv.lang == old_lang or any(tuv.lang == old_lang for tuv in entry.target_tuvs):
                            affected += 1
                
                preview_label.setText(f"Will affect approximately {affected} entries")
            else:
                preview_label.setText("")
        
        old_lang_input.textChanged.connect(update_preview)
        new_lang_input.textChanged.connect(update_preview)
        scope_combo.currentIndexChanged.connect(update_preview)
        
        if dialog.exec():
            old_lang = old_lang_input.text().strip()
            new_lang = new_lang_input.text().strip()
            scope = scope_combo.currentIndex()
            
            if not old_lang or not new_lang:
                QMessageBox.warning(self, "Error", "Please provide both old and new language codes")
                return
            
            changed_count = 0
            
            for entry in self.filtered_entries:
                if scope == 0:  # Source only
                    if entry.source_tuv.lang == old_lang:
                        entry.source_tuv.lang = new_lang
                        changed_count += 1
                elif scope == 1:  # Target only
                    for tuv in entry.target_tuvs:
                        if tuv.lang == old_lang:
                            tuv.lang = new_lang
                            changed_count += 1
                else:  # Both
                    if entry.source_tuv.lang == old_lang:
                        entry.source_tuv.lang = new_lang
                        changed_count += 1
                    for tuv in entry.target_tuvs:
                        if tuv.lang == old_lang:
                            tuv.lang = new_lang
                            changed_count += 1
            
            # Refresh filter panel
            self.filter_panel.populate_from_entries(self.entries)
            
            # Update UI
            self._update_entry_list()
            
            QMessageBox.information(
                self,
                "Bulk Change Language",
                f"Changed language code '{old_lang}' to '{new_lang}' in {changed_count} places"
            )
    
    def _export_xlsx(self, all_entries: bool = False):
        """Export to XLSX"""
        entries_to_export = self.entries if all_entries else self.filtered_entries
        
        if not entries_to_export:
            QMessageBox.warning(
                self,
                "Export",
                f"No entries to export ({'all' if all_entries else 'filtered'} entries)"
            )
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            f"Export {'All' if all_entries else 'Filtered'} to XLSX",
            "export.xlsx",
            "Excel Files (*.xlsx);;All Files (*)"
        )
        
        if file_path:
            try:
                from src.export import export_to_xlsx
                export_to_xlsx(entries_to_export, file_path)
                QMessageBox.information(
                    self,
                    "Export",
                    f"Exported {len(entries_to_export):,} entries to {os.path.basename(file_path)}"
                )
            except Exception as e:
                QMessageBox.critical(self, "Export Error", f"Error exporting to XLSX:\n{str(e)}")
    
    def _export_csv(self, all_entries: bool = False):
        """Export to CSV"""
        entries_to_export = self.entries if all_entries else self.filtered_entries
        
        if not entries_to_export:
            QMessageBox.warning(
                self,
                "Export",
                f"No entries to export ({'all' if all_entries else 'filtered'} entries)"
            )
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            f"Export {'All' if all_entries else 'Filtered'} to CSV",
            "export.csv",
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if file_path:
            try:
                from src.export import export_to_csv
                export_to_csv(entries_to_export, file_path)
                QMessageBox.information(
                    self,
                    "Export",
                    f"Exported {len(entries_to_export):,} entries to {os.path.basename(file_path)}"
                )
            except Exception as e:
                QMessageBox.critical(self, "Export Error", f"Error exporting to CSV:\n{str(e)}")
