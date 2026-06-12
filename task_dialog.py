from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLineEdit, QTextEdit, QPushButton, QComboBox,
    QDateEdit, QMessageBox, QLabel, QCheckBox, QTimeEdit
)
from PyQt6.QtCore import QDate, QTime, Qt
from datetime import datetime


class TaskDialog(QDialog):
    def __init__(self, parent=None, task_data=None):
        super().__init__(parent)
        self.task_data = task_data
        self.setup_ui()
        
        if task_data:
            self.setWindowTitle("Редактирование задачи")
            self.load_task_data()
        else:
            self.setWindowTitle("Новая задача")
    
    def setup_ui(self):
        self.setMinimumSize(550, 550)
        
        self.setStyleSheet("""
            QDialog {
                background-color: #2D2D2D;
            }
            QLabel {
                color: #E0E0E0;
                background-color: transparent;
            }
            QLineEdit, QTextEdit, QComboBox, QDateEdit, QTimeEdit {
                background-color: #3D3D3D;
                color: #E0E0E0;
                border: 1px solid #555;
                border-radius: 5px;
                padding: 5px;
            }
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QDateEdit:focus, QTimeEdit:focus {
                border: 1px solid #E65100;
            }
            QTextEdit {
                background-color: #3D3D3D;
                color: #E0E0E0;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox::down-arrow {
                image: none;
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: #3D3D3D;
                color: #E0E0E0;
                selection-background-color: #E65100;
                border: 1px solid #555;
            }
            QCheckBox {
                color: #E0E0E0;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border-radius: 3px;
                border: 1px solid #555;
                background-color: #3D3D3D;
            }
            QCheckBox::indicator:checked {
                background-color: #E65100;
                border: 1px solid #E65100;
            }
            QCheckBox::indicator:hover {
                border: 1px solid #E65100;
            }
            QPushButton {
                background-color: #E65100;
                color: white;
                border: none;
                padding: 8px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #BF360C;
            }
            QPushButton#cancel_btn {
                background-color: #555;
                color: white;
            }
            QPushButton#cancel_btn:hover {
                background-color: #666;
            }
        """)
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Введите название задачи")
        self.title_edit.setStyleSheet("color: #E0E0E0;")
        form_layout.addRow("Название:", self.title_edit)
        
        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText("Подробное описание задачи...")
        self.desc_edit.setMaximumHeight(100)
        form_layout.addRow("Описание:", self.desc_edit)
        
        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["Низкий", "Средний", "Высокий"])
        form_layout.addRow("Приоритет:", self.priority_combo)
        
        separator = QLabel("═══════════════════════════════════════════")
        separator.setStyleSheet("color: #555;")
        form_layout.addRow(separator)
        
        start_title = QLabel("ДАТА И ВРЕМЯ НАЧАЛА:")
        start_title.setStyleSheet("font-weight: bold; color: #E65100;")
        form_layout.addRow(start_title)
        
        start_datetime_layout = QHBoxLayout()
        self.start_date_edit = QDateEdit()
        self.start_date_edit.setCalendarPopup(True)
        self.start_date_edit.setDate(QDate.currentDate())
        self.start_date_edit.setDisplayFormat("dd.MM.yyyy")
        start_datetime_layout.addWidget(self.start_date_edit)
        
        start_datetime_layout.addWidget(QLabel("в"))
        
        self.start_time_edit = QTimeEdit()
        self.start_time_edit.setTime(QTime.currentTime())
        self.start_time_edit.setDisplayFormat("HH:mm")
        start_datetime_layout.addWidget(self.start_time_edit)
        
        form_layout.addRow(start_datetime_layout)
        
        end_title = QLabel("ДАТА И ВРЕМЯ ОКОНЧАНИЯ:")
        end_title.setStyleSheet("font-weight: bold; color: #E65100;")
        form_layout.addRow(end_title)
        
        end_datetime_layout = QHBoxLayout()
        self.end_date_edit = QDateEdit()
        self.end_date_edit.setCalendarPopup(True)
        self.end_date_edit.setDate(QDate.currentDate().addDays(7))
        self.end_date_edit.setDisplayFormat("dd.MM.yyyy")
        end_datetime_layout.addWidget(self.end_date_edit)
        
        end_datetime_layout.addWidget(QLabel("в"))
        
        self.end_time_edit = QTimeEdit()
        self.end_time_edit.setTime(QTime.currentTime().addSecs(3600))
        self.end_time_edit.setDisplayFormat("HH:mm")
        end_datetime_layout.addWidget(self.end_time_edit)
        
        form_layout.addRow(end_datetime_layout)
        
        layout.addLayout(form_layout)
        
        self.meeting_checkbox = QCheckBox("ВСТРЕЧА")
        self.meeting_checkbox.setToolTip(
            "Если включено, задача считается встречей. На это время другие задачи не будут отображаться.\n"
            "После окончания времени встречи задача автоматически завершится."
        )
        layout.addWidget(self.meeting_checkbox)
        
        layout.addStretch()
        
        buttons_layout = QHBoxLayout()
        
        self.save_btn = QPushButton("Сохранить")
        self.save_btn.clicked.connect(self.on_save)
        
        self.cancel_btn = QPushButton("Отмена")
        self.cancel_btn.setObjectName("cancel_btn")
        self.cancel_btn.clicked.connect(self.reject)
        
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.save_btn)
        buttons_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(buttons_layout)
    
    def on_save(self):
        if not self.title_edit.text().strip():
            QMessageBox.warning(self, "Ошибка", "Название задачи не может быть пустым!")
            return
        
        start_date = self.start_date_edit.date()
        start_time = self.start_time_edit.time()
        end_date = self.end_date_edit.date()
        end_time = self.end_time_edit.time()
        
        start_datetime = datetime(
            start_date.year(), start_date.month(), start_date.day(),
            start_time.hour(), start_time.minute()
        )
        end_datetime = datetime(
            end_date.year(), end_date.month(), end_date.day(),
            end_time.hour(), end_time.minute()
        )
        
        if end_datetime < start_datetime:
            QMessageBox.warning(self, "Ошибка", "Дата и время окончания не могут быть раньше даты и времени начала!")
            return
        
        self.accept()
    
    def load_task_data(self):
        self.title_edit.setText(self.task_data.get('title', ''))
        self.desc_edit.setPlainText(self.task_data.get('description', ''))
        
        priority = self.task_data.get('priority', 1)
        self.priority_combo.setCurrentIndex(priority - 1)
        
        start_date = self.task_data.get('start_date')
        if start_date:
            try:
                date = QDate.fromString(start_date, "yyyy-MM-dd")
                self.start_date_edit.setDate(date)
            except:
                pass
        
        start_time = self.task_data.get('start_time')
        if start_time:
            try:
                time_parts = start_time.split(':')
                if len(time_parts) == 2:
                    time = QTime(int(time_parts[0]), int(time_parts[1]))
                    self.start_time_edit.setTime(time)
            except:
                pass
        
        end_date = self.task_data.get('end_date')
        if end_date:
            try:
                date = QDate.fromString(end_date, "yyyy-MM-dd")
                self.end_date_edit.setDate(date)
            except:
                pass
        
        end_time = self.task_data.get('end_time')
        if end_time:
            try:
                time_parts = end_time.split(':')
                if len(time_parts) == 2:
                    time = QTime(int(time_parts[0]), int(time_parts[1]))
                    self.end_time_edit.setTime(time)
            except:
                pass
        
        meeting = self.task_data.get('meeting', 0)
        self.meeting_checkbox.setChecked(bool(meeting))
    
    def get_task_data(self) -> dict:
        priority_map = {"Низкий": 1, "Средний": 2, "Высокий": 3}
        
        return {
            'title': self.title_edit.text().strip(),
            'description': self.desc_edit.toPlainText(),
            'priority': priority_map[self.priority_combo.currentText()],
            'start_date': self.start_date_edit.date().toString("yyyy-MM-dd"),
            'start_time': self.start_time_edit.time().toString("HH:mm"),
            'end_date': self.end_date_edit.date().toString("yyyy-MM-dd"),
            'end_time': self.end_time_edit.time().toString("HH:mm"),
            'auto_complete': False,
            'meeting': self.meeting_checkbox.isChecked(),
            'color': None,
            'series_id': None
        }