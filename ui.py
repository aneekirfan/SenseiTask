import sys
import core
import ai_engine
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QLabel, QPushButton, QScrollArea, 
                               QFrame, QInputDialog, QMessageBox, QDialog, QLineEdit, QListWidget)
from PySide6.QtCore import Qt, QThread, Signal, QSize, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont, QColor, QPalette, QIcon, QPainter, QLinearGradient, QBrush

# Premium Colors
BG_DEEP_PURPLE = "#130f24"
BG_MIDNIGHT_BLUE = "#0a192f"
SIDEBAR_COLOR = "#1c1833"
CARD_BG = "#221c40"
ACCENT_GREEN = "#00e676"
ACCENT_YELLOW = "#ffea00"
ACCENT_RED = "#ff1744"
TEXT_COLOR = "#e2e8f0"
MUTED_TEXT = "#94a3b8"

STYLESHEET = f"""
    QMainWindow, QDialog {{ background-color: {BG_DEEP_PURPLE}; }}
    QLabel {{ color: {TEXT_COLOR}; font-family: 'Segoe UI'; }}
    QPushButton {{
        background-color: #334155;
        color: {TEXT_COLOR};
        border-radius: 6px;
        padding: 8px 15px;
        font-family: 'Segoe UI';
        font-weight: bold;
    }}
    QPushButton:hover {{ background-color: #475569; }}
    QScrollArea {{ border: none; background-color: transparent; }}
    QScrollBar:vertical {{
        border: none;
        background: {BG_DEEP_PURPLE};
        width: 10px;
        margin: 0px 0px 0px 0px;
    }}
    QScrollBar::handle:vertical {{
        background: #475569;
        min-height: 20px;
        border-radius: 5px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ border: none; background: none; }}
    QLineEdit {{
        background-color: {CARD_BG};
        color: {TEXT_COLOR};
        border: 1px solid #334155;
        border-radius: 6px;
        padding: 5px 10px;
    }}
    QListWidget {{
        background-color: transparent;
        border: none;
        color: {TEXT_COLOR};
    }}
"""

class ScanThread(QThread):
    finished_signal = Signal(list, dict)
    
    def run(self):
        try:
            processes = list(core.get_unique_processes())
        except Exception as e:
            print(f"Fetch err: {e}")
            processes = []
            
        names = [p['name'] for p in processes if not p['whitelisted']]
        
        try:
            analyses = dict(ai_engine.analyze_processes(names))
            print(f"Analyses retrieved for {len(analyses)} items.")
        except Exception as e:
            print(f"Analysis err: {e}")
            analyses = {}
            
        self.finished_signal.emit(processes, analyses)

class VerifyKeyThread(QThread):
    result_signal = Signal(str, bool, str)
    
    def __init__(self, key):
        super().__init__()
        self.key = key
        
    def run(self):
        valid, msg = ai_engine.verify_api_key(self.key)
        self.result_signal.emit(self.key, valid, msg)

class ProcessCard(QFrame):
    def __init__(self, process, analysis, parent=None):
        super().__init__(parent)
        self.process = process
        self.analysis = analysis
        self.parent_ui = parent
        
        self.setObjectName("ProcessCard")
        self.setStyleSheet(f"""
            #ProcessCard {{
                background-color: {CARD_BG};
                border-radius: 12px;
                margin-bottom: 8px;
            }}
        """)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Info Vertical Layout
        info_layout = QVBoxLayout()
        
        # Top row: Name and Badge
        top_row = QHBoxLayout()
        name_lbl = QLabel(process['name'])
        name_lbl.setStyleSheet("font-size: 16px; font-weight: bold;")
        top_row.addWidget(name_lbl)
        
        cat = analysis.get('safety_category', 'Yellow')
        colors = {"Green": ACCENT_GREEN, "Yellow": ACCENT_YELLOW, "Red": ACCENT_RED}
        color = colors.get(cat, ACCENT_YELLOW)
        
        badge = QLabel(cat.upper())
        badge.setStyleSheet(f"""
            QLabel {{
                color: {color};
                border: 1px solid {color};
                border-radius: 10px;
                padding: 2px 8px;
                font-size: 10px;
                font-weight: bold;
                background-color: #2a2a2a;
            }}
        """)
        top_row.addWidget(badge)
        top_row.addStretch()
        info_layout.addLayout(top_row)
        
        # Description
        desc_lbl = QLabel(analysis.get('description', 'Unknown process.'))
        desc_lbl.setStyleSheet(f"color: {MUTED_TEXT}; font-size: 12px;")
        desc_lbl.setWordWrap(True)
        info_layout.addWidget(desc_lbl)
        
        layout.addLayout(info_layout, stretch=1)
        
        # Actions Layout
        action_layout = QHBoxLayout()
        wl_text = "Remove Whitelist" if process['whitelisted'] else "Whitelist"
        wl_btn = QPushButton(wl_text)
        wl_btn.clicked.connect(self.toggle_whitelist)
        action_layout.addWidget(wl_btn)
        
        self.purge_btn = QPushButton("Purge")
        self.purge_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: 1px solid {ACCENT_RED};
                color: {ACCENT_RED};
            }}
            QPushButton:hover {{
                background-color: {ACCENT_RED};
                color: white;
            }}
        """)
        self.purge_btn.clicked.connect(self.purge_process)
        action_layout.addWidget(self.purge_btn)
        
        self.qstop_btn = QPushButton("Quick Stop")
        self.qstop_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: 1px solid {ACCENT_YELLOW};
                color: {ACCENT_YELLOW};
            }}
            QPushButton:hover {{
                background-color: {ACCENT_YELLOW};
                color: {BG_DEEP_PURPLE};
            }}
        """)
        self.qstop_btn.clicked.connect(self.add_to_quick_stop)
        action_layout.addWidget(self.qstop_btn)
        
        layout.addLayout(action_layout)
        
    def add_to_quick_stop(self):
        core.add_to_batch_kill_list(self.process['name'])
        QMessageBox.information(self.parent_ui, "Added", f"{self.process['name']} added to Quick Stop Batch List.")
        
    def purge_process(self):
        try:
            core.kill_process_by_name(self.process['name'])
            if self.parent_ui: self.parent_ui.run_scan()
        except Exception as e:
            QMessageBox.critical(self.parent_ui, "System Protection", f"Failed to purge:\n{str(e)}")
            
    def toggle_whitelist(self):
        wl = core.load_user_whitelist()
        name = self.process['name']
        if name.lower() in wl:
            core.remove_from_whitelist(name)
        else:
            core.add_to_whitelist(name)
        if self.parent_ui: self.parent_ui.run_scan()

class WhitelistDialog(QDialog):
    def __init__(self, parent_ui):
        super().__init__(parent_ui)
        self.parent_ui = parent_ui
        self.setWindowTitle("Whitelist Manager")
        self.setFixedSize(450, 550)
        self.setStyleSheet(STYLESHEET)
        
        layout = QVBoxLayout(self)
        
        title = QLabel("User Whitelist")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        self.list_widget = QListWidget()
        layout.addWidget(self.list_widget, stretch=1)
        
        add_layout = QHBoxLayout()
        self.entry = QLineEdit()
        self.entry.setPlaceholderText("Process name (e.g. app.exe)")
        add_layout.addWidget(self.entry)
        
        add_btn = QPushButton("Add")
        add_btn.clicked.connect(self.add_item)
        add_layout.addWidget(add_btn)
        
        layout.addLayout(add_layout)
        
        remove_btn = QPushButton("Remove Selected")
        remove_btn.setStyleSheet(f"background-color: {ACCENT_RED}; color: white;")
        remove_btn.clicked.connect(self.remove_item)
        layout.addWidget(remove_btn)
        
        self.refresh()
        
    def refresh(self):
        self.list_widget.clear()
        wl = core.load_user_whitelist()
        for item in sorted(wl):
            self.list_widget.addItem(item)
            
    def add_item(self):
        text = self.entry.text().strip()
        if text:
            core.add_to_whitelist(text)
            self.entry.clear()
            self.refresh()
            if self.parent_ui: self.parent_ui.run_scan()
            
    def remove_item(self):
        items = self.list_widget.selectedItems()
        if not items: return
        for it in items:
            core.remove_from_whitelist(it.text())
        self.refresh()
        if self.parent_ui: self.parent_ui.run_scan()

class BatchKillDialog(QDialog):
    def __init__(self, parent_ui):
        super().__init__(parent_ui)
        self.parent_ui = parent_ui
        self.setWindowTitle("Quick Stop Manager")
        self.setFixedSize(500, 600)
        self.setStyleSheet(STYLESHEET)
        
        layout = QVBoxLayout(self)
        
        title = QLabel("Quick Stop Batch List")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        desc = QLabel("Permanently stored processes that can be killed simultaneously. Status is live.")
        desc.setStyleSheet(f"color: {MUTED_TEXT}; font-size: 13px;")
        desc.setWordWrap(True)
        desc.setAlignment(Qt.AlignCenter)
        layout.addWidget(desc)
        
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.list_container = QWidget()
        self.list_layout = QVBoxLayout(self.list_container)
        self.list_layout.setAlignment(Qt.AlignTop)
        self.scroll_area.setWidget(self.list_container)
        layout.addWidget(self.scroll_area, stretch=1)
        
        add_layout = QHBoxLayout()
        self.entry = QLineEdit()
        self.entry.setPlaceholderText("Process name (e.g. app.exe)")
        add_layout.addWidget(self.entry)
        
        add_btn = QPushButton("Add to List")
        add_btn.clicked.connect(self.add_item)
        add_layout.addWidget(add_btn)
        layout.addLayout(add_layout)
        
        exec_btn = QPushButton("KILL ALL RUNNING TARGETS NOW")
        exec_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {ACCENT_RED};
                color: white;
                font-size: 16px;
                padding: 15px;
            }}
            QPushButton:hover {{
                background-color: #d50000;
            }}
        """)
        exec_btn.clicked.connect(self.execute_kill)
        layout.addWidget(exec_btn)
        
        self.refresh()
        
    def refresh(self):
        # Clear existing
        while self.list_layout.count():
            item = self.list_layout.takeAt(0)
            if item.widget(): item.widget().deleteLater()
            
        bkl = core.load_batch_kill_list()
        
        # Check whats actually running right now
        try:
            running_procs = [p['name'].lower() for p in core.get_unique_processes()]
        except:
            running_procs = []
            
        for item in sorted(bkl):
            row = QFrame()
            row.setStyleSheet(f"background-color: {CARD_BG}; border-radius: 6px;")
            r_lay = QHBoxLayout(row)
            
            lbl = QLabel(item)
            lbl.setStyleSheet("font-size: 14px; font-weight: bold;")
            r_lay.addWidget(lbl)
            
            is_running = item.lower() in running_procs
            status_color = ACCENT_GREEN if is_running else MUTED_TEXT
            status_text = "● RUNNING" if is_running else "○ Inactive"
            
            status_lbl = QLabel(status_text)
            status_lbl.setStyleSheet(f"color: {status_color}; font-size: 11px; font-weight: bold;")
            r_lay.addWidget(status_lbl)
            r_lay.addStretch()
            
            rm_btn = QPushButton("Remove")
            rm_btn.setStyleSheet(f"background-color: transparent; border: 1px solid {ACCENT_RED}; color: {ACCENT_RED}; padding: 4px 8px;")
            rm_btn.clicked.connect(lambda _, i=item: self.remove_item(i))
            r_lay.addWidget(rm_btn)
            
            self.list_layout.addWidget(row)
            
    def add_item(self):
        text = self.entry.text().strip()
        if text:
            core.add_to_batch_kill_list(text)
            self.entry.clear()
            self.refresh()
            
    def remove_item(self, item):
        core.remove_from_batch_kill_list(item)
        self.refresh()
        
    def execute_kill(self):
        total = core.execute_batch_kill()
        QMessageBox.information(self, "Batch Kill Complete", f"Successfully terminated {total} total running process instances from the list.")
        self.refresh()
        if self.parent_ui: self.parent_ui.run_scan()

class APIDialog(QDialog):
    def __init__(self, parent_ui):
        super().__init__(parent_ui)
        self.parent_ui = parent_ui
        self.setWindowTitle("API Key Setup")
        self.setMinimumWidth(450)
        self.setStyleSheet(STYLESHEET)
        
        layout = QVBoxLayout(self)
        
        title = QLabel("Google Gemini API Key")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)
        
        self.entry = QLineEdit()
        self.entry.setText(ai_engine.API_KEY)
        layout.addWidget(self.entry)
        
        self.status = QLabel("")
        self.status.setStyleSheet(f"color: {MUTED_TEXT};")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton("Verify & Save")
        self.save_btn.clicked.connect(self.verify_key)
        btn_layout.addWidget(self.save_btn)
        
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        btn_layout.addWidget(cancel)
        layout.addLayout(btn_layout)
        
        self.thread = None
        self.adjustSize()
        
    def verify_key(self):
        key = self.entry.text().strip()
        if not key:
            self.status.setText("Please enter a key.")
            self.status.setStyleSheet(f"color: {ACCENT_RED};")
            self.adjustSize()
            return
            
        self.save_btn.setEnabled(False)
        self.save_btn.setText("Verifying...")
        self.status.setText("Checking key validity on Gemini...")
        self.status.setStyleSheet(f"color: {MUTED_TEXT};")
        self.adjustSize()
        
        self.thread = VerifyKeyThread(key)
        self.thread.result_signal.connect(self.handle_result)
        self.thread.start()
        
    def handle_result(self, key, valid, msg):
        self.save_btn.setEnabled(True)
        self.save_btn.setText("Verify & Save")
        
        if valid:
            self.status.setText("✓ Valid Key Saved!")
            self.status.setStyleSheet(f"color: {ACCENT_GREEN};")
            ai_engine.set_api_key(key)
            if self.parent_ui:
                self.parent_ui.update_api_btn()
                if self.parent_ui.processes:
                    self.parent_ui.run_scan()
            self.accept()
        else:
            fail_text = f"✗ Invalid API Key. {msg}" if msg else "✗ Invalid API Key. Please try again."
            self.status.setText(fail_text)
            self.status.setStyleSheet(f"color: {ACCENT_RED};")
            self.adjustSize()

class SenseiTaskMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SenseiTask - Process Manager")
        self.setMinimumSize(1000, 750)
        self.setStyleSheet(STYLESHEET)
        
        self.processes = []
        self.analyses = {}
        self.scan_thread = None
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0,0,0,0)
        main_layout.setSpacing(0)
        
        # Sidebar
        sidebar = QFrame()
        sidebar.setFixedWidth(240)
        sidebar.setStyleSheet(f"background-color: {SIDEBAR_COLOR};")
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(20, 40, 20, 20)
        
        title = QLabel("SenseiTask")
        title.setStyleSheet("font-size: 26px; font-weight: bold; font-family: 'Space Grotesk';")
        side_layout.addWidget(title)
        side_layout.addSpacing(30)
        
        self.scan_btn = QPushButton("Scan Core")
        self.scan_btn.setStyleSheet(f"background-color: #6200ea; font-size: 15px; padding: 12px;")
        self.scan_btn.clicked.connect(self.run_scan)
        side_layout.addWidget(self.scan_btn)
        
        wl_btn = QPushButton("Whitelist Manager")
        wl_btn.setStyleSheet("background-color: transparent; border: 1px solid #334155;")
        wl_btn.clicked.connect(lambda: WhitelistDialog(self).exec())
        side_layout.addWidget(wl_btn)
        
        qstop_m = QPushButton("Quick Stop Manager")
        qstop_m.setStyleSheet("background-color: transparent; border: 1px solid #334155;")
        qstop_m.clicked.connect(lambda: BatchKillDialog(self).exec())
        side_layout.addWidget(qstop_m)
        
        side_layout.addStretch()
        
        self.api_btn = QPushButton("Set API Key")
        self.api_btn.clicked.connect(lambda: APIDialog(self).exec())
        side_layout.addWidget(self.api_btn)
        
        info = QLabel("AI limits active\nGemini 3.1 Flash-Lite preview")
        info.setStyleSheet(f"color: {MUTED_TEXT}; font-size: 10px;")
        info.setAlignment(Qt.AlignCenter)
        side_layout.addWidget(info)
        
        main_layout.addWidget(sidebar)
        
        # Content Area
        self.content_area = QWidget()
        self.content_area.setStyleSheet(f"background-color: {BG_DEEP_PURPLE};")
        content_layout = QVBoxLayout(self.content_area)
        content_layout.setContentsMargins(25, 25, 25, 25)
        
        # Empty State
        self.empty_widget = QWidget()
        empty_layout = QVBoxLayout(self.empty_widget)
        empty_layout.setAlignment(Qt.AlignCenter)
        
        e_title = QLabel("Ready to Scan")
        e_title.setStyleSheet("font-size: 36px; font-weight: bold;")
        e_title.setAlignment(Qt.AlignCenter)
        empty_layout.addWidget(e_title)
        
        e_sub = QLabel("Click 'Start Initial Scan' to analyze running processes using AI.")
        e_sub.setStyleSheet(f"font-size: 15px; color: {MUTED_TEXT};")
        e_sub.setAlignment(Qt.AlignCenter)
        empty_layout.addWidget(e_sub)
        
        e_btn = QPushButton("Start Initial Scan")
        e_btn.setStyleSheet(f"background-color: #6200ea; font-size: 16px; padding: 15px; margin-top: 30px;")
        e_btn.setFixedWidth(220)
        e_btn.clicked.connect(self.run_scan)
        empty_layout.addWidget(e_btn, alignment=Qt.AlignCenter)
        
        content_layout.addWidget(self.empty_widget)
        
        # Loading State
        self.loading_lbl = QLabel("Scanning & Analyzing Processes...\n(This might take a moment based on Gemini API speed)")
        self.loading_lbl.setStyleSheet("font-size: 20px; font-weight: bold;")
        self.loading_lbl.setAlignment(Qt.AlignCenter)
        self.loading_lbl.hide()
        content_layout.addWidget(self.loading_lbl)
        
        # Grid Area
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.grid_container = QWidget()
        self.grid_layout = QVBoxLayout(self.grid_container)
        self.grid_layout.setAlignment(Qt.AlignTop)
        self.scroll_area.setWidget(self.grid_container)
        self.scroll_area.hide()
        
        content_layout.addWidget(self.scroll_area)
        main_layout.addWidget(self.content_area, stretch=1)
        
        self.update_api_btn()
        
    def update_api_btn(self):
        if ai_engine.API_KEY:
            self.api_btn.setText("Edit API Key")
        else:
            self.api_btn.setText("Set API Key")
            
    def run_scan(self):
        self.empty_widget.hide()
        self.scroll_area.hide()
        self.loading_lbl.show()
        
        # Run in PySide QThread to cleanly release UI lock
        self.scan_thread = ScanThread()
        self.scan_thread.finished_signal.connect(self._handle_scan_result)
        self.scan_thread.start()
        
    def _handle_scan_result(self, raw_procs, analyses):
        self.processes = raw_procs
        self.analyses = analyses
        self.loading_lbl.hide()
        
        # Clear existing cards
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            widget = item.widget()
            if widget: widget.deleteLater()
            
        if not self.processes:
            lbl = QLabel("No processes found.")
            lbl.setAlignment(Qt.AlignCenter)
            self.grid_layout.addWidget(lbl)
            self.scroll_area.show()
            return
            
        priority = {"Red": 0, "Yellow": 1, "Green": 2}
        def sort_key(p):
            if p['whitelisted']: return 3
            cat = self.analyses.get(p['name'].lower(), {}).get('safety_category', 'Yellow')
            return priority.get(cat, 1)
            
        sorted_procs = sorted(self.processes, key=sort_key)
        
        # PySide6 handles hundreds of widgets effortlessly via hardware drawing
        for p in sorted_procs:
            if p['whitelisted']:
                anal = {"description": "User whitelisted process. Considered safe.", "safety_category": "Green"}
            else:
                anal = self.analyses.get(p['name'].lower(), {})
                
            card = ProcessCard(p, anal, self)
            self.grid_layout.addWidget(card)
            
        self.scroll_area.show()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SenseiTaskMainWindow()
    window.show()
    sys.exit(app.exec())
