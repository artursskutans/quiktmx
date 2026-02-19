#!/usr/bin/env python3
"""
quikTMX - PyQt6 Main Entry Point
A desktop application for viewing, editing, and managing TMX translation memory files.
"""
import sys
import os
import warnings

# Suppress macOS-specific warnings
os.environ['QT_LOGGING_RULES'] = 'qt.text.font.db=false'

# Suppress TSM (Text Services Manager) warnings on macOS
# This is a harmless macOS system message that can be safely ignored
if sys.platform == 'darwin':
    # Suppress CFMessagePort warnings
    os.environ['QT_MAC_DISABLE_FOREGROUND_APPLICATION_TRANSFORM'] = '1'
    
    # Redirect stderr to suppress TSM warnings (only for this specific message)
    import logging
    logging.getLogger().setLevel(logging.ERROR)

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont
from ui.main_window_qt import MainWindow


def main():
    """Main application entry point"""
    # Suppress specific warnings
    warnings.filterwarnings('ignore', category=RuntimeWarning, message='.*font.*')
    
    # Suppress macOS TSM warnings by filtering stderr
    if sys.platform == 'darwin':
        import io
        # Create a filter for stderr that suppresses TSM messages
        class TSMFilter:
            def __init__(self, original_stderr):
                self.original_stderr = original_stderr
                self.buffer = io.StringIO()
            
            def write(self, message):
                # Filter out TSM-related messages
                if 'TSMSendMessageToUIServer' not in message and 'CFMessagePortSendRequest' not in message:
                    self.original_stderr.write(message)
            
            def flush(self):
                self.original_stderr.flush()
        
        # Only apply filter if stderr is a TTY (not redirected)
        if sys.stderr.isatty():
            sys.stderr = TSMFilter(sys.stderr)
    
    app = QApplication(sys.argv)
    app.setApplicationName("quikTMX")
    
    # Set a default font to avoid system font warnings
    default_font = QFont("Helvetica", 10)
    app.setFont(default_font)
    
    # Apply modern dark theme (optional - can be customized)
    # Uncomment to use qdarkstyle:
    # import qdarkstyle
    # app.setStyleSheet(qdarkstyle.load_stylesheet_pyqt6())
    
    # Or apply custom modern stylesheet
    app.setStyleSheet("""
        QMainWindow {
            background-color: #2b2b2b;
        }
        QTableWidget {
            background-color: #323232;
            color: #e0e0e0;
            gridline-color: #404040;
            border: 1px solid #404040;
            border-radius: 4px;
        }
        QTableWidget::item {
            padding: 4px;
        }
        QTableWidget::item:selected {
            background-color: #0e639c;
            color: white;
        }
        QHeaderView::section {
            background-color: #3c3c3c;
            color: #e0e0e0;
            padding: 8px;
            border: none;
            font-weight: bold;
        }
        QPushButton {
            background-color: #0e639c;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            font-weight: 500;
        }
        QPushButton:hover {
            background-color: #1177bb;
        }
        QPushButton:pressed {
            background-color: #0a4d7a;
        }
        QPushButton:disabled {
            background-color: #404040;
            color: #808080;
        }
        QLabel {
            color: #e0e0e0;
        }
        QStatusBar {
            background-color: #323232;
            color: #e0e0e0;
        }
        QMenuBar {
            background-color: #2b2b2b;
            color: #e0e0e0;
        }
        QMenuBar::item:selected {
            background-color: #404040;
        }
        QMenu {
            background-color: #323232;
            color: #e0e0e0;
            border: 1px solid #404040;
        }
        QMenu::item:selected {
            background-color: #0e639c;
        }
        QToolBar {
            background-color: #323232;
            border: none;
            spacing: 4px;
        }
        QSplitter::handle {
            background-color: #404040;
        }
    """)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
