import sys
import json
from datetime import datetime, timedelta, date
from pathlib import Path
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                               QHBoxLayout, QPushButton, QLabel, QDialog,
                               QTableWidget, QTableWidgetItem, QComboBox,
                               QDateEdit, QMessageBox, QFrame, QHeaderView,
                               QSystemTrayIcon, QMenu)
from PySide6.QtCore import QTimer, Qt, QDate
from PySide6.QtGui import QFont, QPalette, QColor, QIcon, QAction


class TimeTracker(QMainWindow):
    def __init__(self):
        super().__init__()
        self.data_file = Path("work_hours.json")
        self.is_running = False
        self.is_paused = False
        self.session_start = None
        self.session_elapsed = 0  # seconds elapsed in current session
        self.pause_start = None
        self.total_pause_time = 0  # total pause time in current session
        self.is_really_exiting = False  # Flag to track if we're actually exiting

        self.load_data()
        self.init_ui()
        self.setup_timer()
        self.setup_system_tray()

    def init_ui(self):
        self.setWindowTitle("Work Hours Tracker")
        self.setMinimumSize(500, 400)

        # Set window icon
        icon_path = Path("app_icon.png")
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

        # Set window background to black
        self.setStyleSheet("QMainWindow { background-color: #000000; }")

        # Main widget and layout
        main_widget = QWidget()
        main_widget.setStyleSheet("QWidget { background-color: #000000; }")
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)

        # Title
        title = QLabel("Work Hours Tracker")
        title_font = QFont("Segoe UI", 20, QFont.Bold)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #FFD700; padding: 10px; font-family: 'Segoe UI', Arial, sans-serif;")
        layout.addWidget(title)

        # Current session display
        self.session_label = QLabel("Ready to start tracking")
        session_font = QFont("Segoe UI", 13)
        self.session_label.setFont(session_font)
        self.session_label.setAlignment(Qt.AlignCenter)
        self.session_label.setStyleSheet("color: #DAA520; padding: 10px; font-family: 'Segoe UI', Arial, sans-serif;")
        layout.addWidget(self.session_label)

        # Timer display
        self.timer_label = QLabel("00:00:00")
        timer_font = QFont("Segoe UI", 52, QFont.Bold)
        self.timer_label.setFont(timer_font)
        self.timer_label.setAlignment(Qt.AlignCenter)
        self.timer_label.setStyleSheet(
            "color: #FFD700; padding: 20px; background: #1a1a1a; border: 2px solid #FFD700; border-radius: 10px; font-family: 'Segoe UI', Arial, sans-serif;")
        layout.addWidget(self.timer_label)

        # Today's total
        self.today_total_label = QLabel("Today's total: 0h 0m")
        today_font = QFont("Segoe UI", 12, QFont.Bold)
        self.today_total_label.setFont(today_font)
        self.today_total_label.setAlignment(Qt.AlignCenter)
        self.today_total_label.setStyleSheet(
            "color: #FFD700; padding: 10px; font-family: 'Segoe UI', Arial, sans-serif;")
        layout.addWidget(self.today_total_label)

        # Buttons container
        button_container = QHBoxLayout()
        button_container.setSpacing(15)

        # Start/Stop button
        self.start_stop_btn = QPushButton("Start")
        self.start_stop_btn.setMinimumHeight(60)
        self.start_stop_btn.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.start_stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #FFD700;
                color: #000000;
                border: 2px solid #FFD700;
                border-radius: 8px;
                font-weight: bold;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QPushButton:hover {
                background-color: #FFC700;
                border: 2px solid #FFC700;
            }
            QPushButton:pressed {
                background-color: #DAA520;
                border: 2px solid #DAA520;
            }
        """)
        self.start_stop_btn.clicked.connect(self.toggle_tracking)
        button_container.addWidget(self.start_stop_btn)

        # Pause/Resume button
        self.pause_resume_btn = QPushButton("⏸ Pause")
        self.pause_resume_btn.setMinimumHeight(60)
        self.pause_resume_btn.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.pause_resume_btn.setEnabled(False)
        self.pause_resume_btn.setStyleSheet("""
            QPushButton {
                background-color: #B8860B;
                color: #000000;
                border: 2px solid #B8860B;
                border-radius: 8px;
                font-weight: bold;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QPushButton:hover {
                background-color: #DAA520;
                border: 2px solid #DAA520;
            }
            QPushButton:pressed {
                background-color: #996515;
                border: 2px solid #996515;
            }
            QPushButton:disabled {
                background-color: #333333;
                color: #666666;
                border: 2px solid #333333;
            }
        """)
        self.pause_resume_btn.clicked.connect(self.toggle_pause)
        button_container.addWidget(self.pause_resume_btn)

        layout.addLayout(button_container)

        # History button - centered and narrower
        history_btn_container = QHBoxLayout()
        history_btn_container.addStretch()

        history_btn = QPushButton("View History")
        history_btn.setMinimumHeight(50)
        history_btn.setMinimumWidth(250)
        history_btn.setMaximumWidth(350)
        history_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        history_btn.setStyleSheet("""
            QPushButton {
                background-color: #000000;
                color: #FFD700;
                border: 2px solid #FFD700;
                border-radius: 8px;
                font-weight: bold;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QPushButton:hover {
                background-color: #1a1a1a;
                border: 2px solid #FFC700;
            }
            QPushButton:pressed {
                background-color: #FFD700;
                color: #000000;
            }
        """)
        history_btn.clicked.connect(self.show_history)
        history_btn_container.addWidget(history_btn)
        history_btn_container.addStretch()

        layout.addLayout(history_btn_container)

        layout.addStretch()

        self.update_today_total()

    def setup_system_tray(self):
        """Setup system tray icon with menu"""
        # Create system tray icon
        icon_path = Path("app_icon.png")
        if icon_path.exists():
            tray_icon = QIcon(str(icon_path))
        else:
            # Fallback to default icon if app_icon.png doesn't exist
            tray_icon = self.style().standardIcon(self.style().StandardPixmap.SP_ComputerIcon)

        self.tray_icon = QSystemTrayIcon(tray_icon, self)

        # Create tray menu
        tray_menu = QMenu()

        # Show action
        show_action = QAction("Show", self)
        show_action.triggered.connect(self.show_window)
        tray_menu.addAction(show_action)

        # Hide action
        hide_action = QAction("Hide", self)
        hide_action.triggered.connect(self.hide_window)
        tray_menu.addAction(hide_action)

        # Separator
        tray_menu.addSeparator()

        # Exit action
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.really_exit)
        tray_menu.addAction(exit_action)

        # Set menu to tray icon
        self.tray_icon.setContextMenu(tray_menu)

        # Handle double-click on tray icon
        self.tray_icon.activated.connect(self.tray_icon_activated)

        # Show tray icon
        self.tray_icon.show()

    def tray_icon_activated(self, reason):
        """Handle tray icon click events"""
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.toggle_window()

    def show_window(self):
        """Show the main window"""
        self.show()
        self.activateWindow()
        self.raise_()

    def hide_window(self):
        """Hide the main window"""
        self.hide()

    def toggle_window(self):
        """Toggle window visibility"""
        if self.isVisible():
            self.hide_window()
        else:
            self.show_window()

    def really_exit(self):
        """Actually exit the application"""
        # Check if tracking is active
        if self.is_running:
            reply = QMessageBox.question(
                self, 'Tracking Active',
                'You have an active session. Stop and save before exiting?',
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.Yes
            )

            if reply == QMessageBox.Yes:
                self.stop_session()

        # Set flag and quit
        self.is_really_exiting = True
        self.tray_icon.hide()
        QApplication.quit()

    def setup_timer(self):
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_display)

    def toggle_tracking(self):
        if not self.is_running:
            # Start tracking
            self.is_running = True
            self.is_paused = False
            self.session_start = datetime.now()
            self.session_elapsed = 0
            self.total_pause_time = 0

            self.start_stop_btn.setText("⏹ Stop")
            self.start_stop_btn.setStyleSheet("""
                QPushButton {
                    background-color: #8B0000;
                    color: #FFD700;
                    border: 2px solid #8B0000;
                    border-radius: 8px;
                    font-weight: bold;
                    font-family: 'Segoe UI', Arial, sans-serif;
                }
                QPushButton:hover {
                    background-color: #A52A2A;
                    border: 2px solid #A52A2A;
                }
                QPushButton:pressed {
                    background-color: #640000;
                    border: 2px solid #640000;
                }
            """)
            self.pause_resume_btn.setEnabled(True)
            self.session_label.setText(f"Started at {self.session_start.strftime('%I:%M:%S %p')}")
            self.session_label.setStyleSheet(
                "color: #FFD700; padding: 10px; font-family: 'Segoe UI', Arial, sans-serif;")
            self.update_timer.start(1000)  # Update every second
        else:
            # Stop tracking
            self.stop_session()

    def toggle_pause(self):
        if not self.is_paused:
            # Pause
            self.is_paused = True
            self.pause_start = datetime.now()
            self.pause_resume_btn.setText("Resume")
            self.session_label.setText("PAUSED")
            self.session_label.setStyleSheet(
                "color: #B8860B; padding: 10px; font-family: 'Segoe UI', Arial, sans-serif;")
        else:
            # Resume
            self.is_paused = False
            if self.pause_start:
                pause_duration = (datetime.now() - self.pause_start).total_seconds()
                self.total_pause_time += pause_duration
                self.pause_start = None
            self.pause_resume_btn.setText("⏸ Pause")
            self.session_label.setText(f"Started at {self.session_start.strftime('%I:%M:%S %p')}")
            self.session_label.setStyleSheet(
                "color: #FFD700; padding: 10px; font-family: 'Segoe UI', Arial, sans-serif;")

    def stop_session(self):
        if self.session_start:
            # If paused, add current pause time
            if self.is_paused and self.pause_start:
                pause_duration = (datetime.now() - self.pause_start).total_seconds()
                self.total_pause_time += pause_duration

            end_time = datetime.now()
            total_seconds = (end_time - self.session_start).total_seconds() - self.total_pause_time
            total_hours = total_seconds / 3600

            # Save session
            session = {
                "date": self.session_start.strftime("%Y-%m-%d"),
                "start_time": self.session_start.strftime("%H:%M:%S"),
                "end_time": end_time.strftime("%H:%M:%S"),
                "total_seconds": int(total_seconds),
                "total_hours": round(total_hours, 2),
                "pause_time_seconds": int(self.total_pause_time)
            }

            self.data["sessions"].append(session)
            self.save_data()

        # Reset UI
        self.is_running = False
        self.is_paused = False
        self.session_start = None
        self.session_elapsed = 0
        self.total_pause_time = 0
        self.pause_start = None

        self.start_stop_btn.setText("Start")
        self.start_stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #FFD700;
                color: #000000;
                border: 2px solid #FFD700;
                border-radius: 8px;
                font-weight: bold;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QPushButton:hover {
                background-color: #FFC700;
                border: 2px solid #FFC700;
            }
            QPushButton:pressed {
                background-color: #DAA520;
                border: 2px solid #DAA520;
            }
        """)
        self.pause_resume_btn.setText("⏸ Pause")
        self.pause_resume_btn.setEnabled(False)
        self.session_label.setText("Session saved! Ready to start new session")
        self.session_label.setStyleSheet("color: #DAA520; padding: 10px; font-family: 'Segoe UI', Arial, sans-serif;")
        self.timer_label.setText("00:00:00")
        self.update_timer.stop()

        self.update_today_total()

    def update_display(self):
        if self.is_running and not self.is_paused:
            elapsed = (datetime.now() - self.session_start).total_seconds() - self.total_pause_time
            hours = int(elapsed // 3600)
            minutes = int((elapsed % 3600) // 60)
            seconds = int(elapsed % 60)
            self.timer_label.setText(f"{hours:02d}:{minutes:02d}:{seconds:02d}")
        elif self.is_paused:
            # Keep showing the time at pause
            elapsed = self.session_elapsed - self.total_pause_time
            if self.pause_start:
                # Don't count current pause yet
                pause_so_far = (datetime.now() - self.pause_start).total_seconds()
                elapsed = (self.pause_start - self.session_start).total_seconds() - self.total_pause_time
            else:
                elapsed = (datetime.now() - self.session_start).total_seconds() - self.total_pause_time
            hours = int(elapsed // 3600)
            minutes = int((elapsed % 3600) // 60)
            seconds = int(elapsed % 60)
            self.timer_label.setText(f"{hours:02d}:{minutes:02d}:{seconds:02d}")

    def update_today_total(self):
        today = date.today().strftime("%Y-%m-%d")
        total_seconds = sum(s["total_seconds"] for s in self.data["sessions"] if s["date"] == today)
        hours = int(total_seconds // 3600)
        minutes = int((total_seconds % 3600) // 60)
        self.today_total_label.setText(f"Today's total: {hours}h {minutes}m")

    def show_history(self):
        dialog = HistoryDialog(self.data["sessions"], self)
        if dialog.exec():
            # Refresh today's total if sessions were deleted
            self.update_today_total()

    def load_data(self):
        if self.data_file.exists():
            with open(self.data_file, 'r') as f:
                self.data = json.load(f)
        else:
            self.data = {"sessions": []}

    def save_data(self):
        with open(self.data_file, 'w') as f:
            json.dump(self.data, f, indent=2)

    def closeEvent(self, event):
        """Override close event to minimize to tray instead of closing"""
        if self.is_really_exiting:
            # Actually close the application
            event.accept()
        else:
            # Just hide to system tray
            event.ignore()
            self.hide()


class HistoryDialog(QDialog):
    def __init__(self, sessions, parent=None):
        super().__init__(parent)
        self.sessions = sessions
        self.parent_tracker = parent
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Work History")
        self.setMinimumSize(900, 600)

        # Set dialog background to black
        self.setStyleSheet("QDialog { background-color: #000000; }")

        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # Title
        title = QLabel("Work History")
        title_font = QFont("Segoe UI", 16, QFont.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: #FFD700; padding: 10px; font-family: 'Segoe UI', Arial, sans-serif;")
        layout.addWidget(title)

        # Filter controls
        filter_layout = QHBoxLayout()

        filter_label = QLabel("Filter:")
        filter_label.setStyleSheet("color: #FFD700; font-size: 11pt; font-family: 'Segoe UI', Arial, sans-serif;")
        filter_layout.addWidget(filter_label)

        self.filter_combo = QComboBox()
        self.filter_combo.addItems([
            "All Time",
            "Today",
            "Last 2 Days",
            "Last 7 Days",
            "Last 30 Days",
            "Custom Range"
        ])
        self.filter_combo.setFont(QFont("Segoe UI", 10))
        self.filter_combo.setStyleSheet("""
            QComboBox {
                background-color: #1a1a1a;
                color: #FFD700;
                border: 2px solid #FFD700;
                border-radius: 5px;
                padding: 5px;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: #1a1a1a;
                color: #FFD700;
                selection-background-color: #FFD700;
                selection-color: #000000;
            }
        """)
        self.filter_combo.currentTextChanged.connect(self.apply_filter)
        filter_layout.addWidget(self.filter_combo)

        from_label = QLabel("From:")
        from_label.setStyleSheet("color: #FFD700; font-size: 11pt; font-family: 'Segoe UI', Arial, sans-serif;")
        filter_layout.addWidget(from_label)

        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDate(QDate.currentDate().addDays(-7))
        self.date_from.setEnabled(False)
        self.date_from.setFont(QFont("Segoe UI", 10))
        self.date_from.setStyleSheet("""
            QDateEdit {
                background-color: #1a1a1a;
                color: #FFD700;
                border: 2px solid #FFD700;
                border-radius: 5px;
                padding: 5px;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
        """)
        self.date_from.dateChanged.connect(self.apply_custom_filter)
        filter_layout.addWidget(self.date_from)

        to_label = QLabel("To:")
        to_label.setStyleSheet("color: #FFD700; font-size: 11pt; font-family: 'Segoe UI', Arial, sans-serif;")
        filter_layout.addWidget(to_label)

        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDate(QDate.currentDate())
        self.date_to.setEnabled(False)
        self.date_to.setFont(QFont("Segoe UI", 10))
        self.date_to.setStyleSheet("""
            QDateEdit {
                background-color: #1a1a1a;
                color: #FFD700;
                border: 2px solid #FFD700;
                border-radius: 5px;
                padding: 5px;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
        """)
        self.date_to.dateChanged.connect(self.apply_custom_filter)
        filter_layout.addWidget(self.date_to)

        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        # Summary label
        self.summary_label = QLabel()
        summary_font = QFont("Segoe UI", 11, QFont.Bold)
        self.summary_label.setFont(summary_font)
        self.summary_label.setStyleSheet(
            "color: #FFD700; padding: 10px; background: #1a1a1a; border: 2px solid #FFD700; border-radius: 5px; font-family: 'Segoe UI', Arial, sans-serif;")
        layout.addWidget(self.summary_label)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Date", "Start Time", "End Time", "Duration", "Pause Time", "Action"])
        self.table.horizontalHeader().setStretchLastSection(False)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        self.table.setAlternatingRowColors(True)
        self.table.setFont(QFont("Segoe UI", 10))
        self.table.setStyleSheet("""
            QTableWidget {
                gridline-color: #FFD700;
                background-color: #000000;
                color: #FFD700;
                border: 2px solid #FFD700;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QTableWidget::item {
                padding: 5px;
            }
            QTableWidget::item:alternate {
                background-color: #0a0a0a;
            }
            QHeaderView::section {
                background-color: #1a1a1a;
                color: #FFD700;
                padding: 8px;
                font-weight: bold;
                border: 1px solid #FFD700;
                font-size: 10pt;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
        """)
        layout.addWidget(self.table)

        # Close button - centered and smaller
        close_btn_container = QHBoxLayout()
        close_btn_container.addStretch()

        close_btn = QPushButton("Close")
        close_btn.setMinimumHeight(35)
        close_btn.setMinimumWidth(200)
        close_btn.setMaximumWidth(150)
        close_btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #1a1a1a;
                color: #FFD700;
                border: 2px solid #FFD700;
                border-radius: 5px;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QPushButton:hover {
                background-color: #FFD700;
                color: #000000;
            }
        """)
        close_btn.clicked.connect(self.close)
        close_btn_container.addWidget(close_btn)
        close_btn_container.addStretch()

        layout.addLayout(close_btn_container)

        self.apply_filter("All Time")

    def delete_session(self, session_index):
        reply = QMessageBox.question(
            self, 'Delete Session',
            'Are you sure you want to delete this session?',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            # Remove from sessions list
            del self.sessions[session_index]

            # Save to JSON
            if self.parent_tracker:
                self.parent_tracker.save_data()

            # Refresh the table
            current_filter = self.filter_combo.currentText()
            self.apply_filter(current_filter)

    def apply_filter(self, filter_text):
        if filter_text == "Custom Range":
            self.date_from.setEnabled(True)
            self.date_to.setEnabled(True)
            self.apply_custom_filter()
        else:
            self.date_from.setEnabled(False)
            self.date_to.setEnabled(False)

            today = date.today()

            if filter_text == "All Time":
                filtered = self.sessions
            elif filter_text == "Today":
                filtered = [s for s in self.sessions if s["date"] == today.strftime("%Y-%m-%d")]
            elif filter_text == "Last 2 Days":
                cutoff = (today - timedelta(days=1)).strftime("%Y-%m-%d")
                filtered = [s for s in self.sessions if s["date"] >= cutoff]
            elif filter_text == "Last 7 Days":
                cutoff = (today - timedelta(days=6)).strftime("%Y-%m-%d")
                filtered = [s for s in self.sessions if s["date"] >= cutoff]
            elif filter_text == "Last 30 Days":
                cutoff = (today - timedelta(days=29)).strftime("%Y-%m-%d")
                filtered = [s for s in self.sessions if s["date"] >= cutoff]
            else:
                filtered = self.sessions

            self.populate_table(filtered)

    def apply_custom_filter(self):
        date_from = self.date_from.date().toPython().strftime("%Y-%m-%d")
        date_to = self.date_to.date().toPython().strftime("%Y-%m-%d")

        filtered = [s for s in self.sessions if date_from <= s["date"] <= date_to]
        self.populate_table(filtered)

    def populate_table(self, sessions):
        # Sort by date and time (newest first)
        sorted_sessions = sorted(sessions, key=lambda x: (x["date"], x["start_time"]), reverse=True)

        self.table.setRowCount(len(sorted_sessions))

        total_seconds = 0
        for i, session in enumerate(sorted_sessions):
            # Find the original index in self.sessions
            original_index = self.sessions.index(session)

            self.table.setItem(i, 0, QTableWidgetItem(session["date"]))
            self.table.setItem(i, 1, QTableWidgetItem(session["start_time"]))
            self.table.setItem(i, 2, QTableWidgetItem(session["end_time"]))

            # Duration
            hours = int(session["total_seconds"] // 3600)
            minutes = int((session["total_seconds"] % 3600) // 60)
            self.table.setItem(i, 3, QTableWidgetItem(f"{hours}h {minutes}m"))

            # Pause time
            pause_seconds = session.get("pause_time_seconds", 0)
            pause_minutes = int(pause_seconds // 60)
            self.table.setItem(i, 4, QTableWidgetItem(f"{pause_minutes}m"))

            # Delete button
            delete_btn = QPushButton("Delete")
            delete_btn.setFont(QFont("Segoe UI", 9, QFont.Bold))
            delete_btn.setStyleSheet("""
                QPushButton {
                    background-color: #8B0000;
                    color: #FFD700;
                    border: 1px solid #FFD700;
                    border-radius: 3px;
                    padding: 5px;
                    font-family: 'Segoe UI', Arial, sans-serif;
                }
                QPushButton:hover {
                    background-color: #A52A2A;
                }
            """)
            delete_btn.clicked.connect(lambda checked, idx=original_index: self.delete_session(idx))
            self.table.setCellWidget(i, 5, delete_btn)

            total_seconds += session["total_seconds"]

        # Update summary
        total_hours = int(total_seconds // 3600)
        total_minutes = int((total_seconds % 3600) // 60)
        avg_hours = round(total_hours / max(len(sorted_sessions), 1), 1)
        self.summary_label.setText(
            f"Total: {total_hours}h {total_minutes}m  |  "
            f"Sessions: {len(sorted_sessions)}  |  "
            f"Average: {avg_hours}h per session"
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Set application-wide style
    app.setStyle("Fusion")

    window = TimeTracker()
    window.show()
    sys.exit(app.exec())