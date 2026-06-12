from PyQt6.QtWidgets import QFrame, QHBoxLayout, QPushButton, QLabel
from PyQt6.QtCore import Qt


def truncate_title(title: str, max_length: int = 20) -> str:
    """Обрезать название задачи до указанной длины"""
    if not title:
        return "Без названия"
    if len(title) > max_length:
        return title[:max_length] + "..."
    return title


class TaskItemWidget(QFrame):
    """Виджет для одной задачи - цвета по статусу (жёлтый/зелёный)"""
    
    def __init__(self, task_data: dict, current_date, parent=None, on_status_changed=None, on_delete=None, on_edit=None):
        super().__init__(parent)
        self.task_data = task_data
        self.current_date = current_date
        self.on_status_changed = on_status_changed
        self.on_delete = on_delete
        self.on_edit = on_edit
        self.setup_ui()
        self.update_style()
    
    def setup_ui(self):
        layout = QHBoxLayout()
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)
        
        self.complete_btn = QPushButton()
        self.complete_btn.setFixedSize(22, 22)
        self.complete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.complete_btn.clicked.connect(self.on_complete_clicked)
        layout.addWidget(self.complete_btn)
        
        full_title = self.task_data.get('title', 'Без названия')
        display_title = truncate_title(full_title, 20)
        self.title_label = QLabel(display_title)
        self.title_label.setStyleSheet("font-size: 11px; font-weight: bold; color: #000000; background-color: transparent; border: none;")
        self.title_label.setWordWrap(False)
        self.title_label.setToolTip(full_title)
        layout.addWidget(self.title_label, 1)
        
        priority = self.task_data.get('priority', 1)
        priority_text = "★" * priority + "☆" * (3 - priority)
        self.priority_label = QLabel(priority_text)
        self.priority_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #ff0000; background-color: transparent; border: none;")
        self.priority_label.setFixedWidth(50)
        self.priority_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.priority_label)
        
        self.delete_btn = QPushButton("✖")
        self.delete_btn.setFixedSize(22, 22)
        self.delete_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                font-size: 12px;
                font-weight: bold;
                color: #ff4444;
            }
            QPushButton:hover {
                background-color: rgba(244, 67, 54, 0.2);
                color: #ff0000;
            }
        """)
        self.delete_btn.clicked.connect(self.on_delete_clicked)
        layout.addWidget(self.delete_btn)
        
        self.setLayout(layout)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
    
    def update_style(self):
        status = self.task_data.get('status', 'in_progress')
        
        if status == 'done':
            self.setStyleSheet("""
                QFrame {
                    background-color: #2E7D32;
                    border: none;
                    margin: 0px;
                    border-radius: 5px;
                }
            """)
            self.title_label.setStyleSheet("font-size: 11px; font-weight: bold; color: #ffffff; text-decoration: line-through; background-color: transparent; border: none;")
            self.priority_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #ff8888; background-color: transparent; border: none;")
            self.complete_btn.setStyleSheet("""
                QPushButton {
                    background-color: #4caf50;
                    border: 1px solid #2e7d32;
                    color: white;
                    font-size: 11px;
                }
                QPushButton:hover {
                    background-color: #2e7d32;
                }
            """)
            self.complete_btn.setText("✓")
        else:
            self.setStyleSheet("""
                QFrame {
                    background-color: #FFF9C4;
                    border: none;
                    margin: 0px;
                    border-radius: 5px;
                }
                QFrame:hover {
                    background-color: #FFF59D;
                }
            """)
            self.title_label.setStyleSheet("font-size: 11px; font-weight: bold; color: #000000; background-color: transparent; border: none;")
            self.priority_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #ff0000; background-color: transparent; border: none;")
            self.complete_btn.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    border: 1px solid #ffc107;
                    color: #ff9800;
                    font-size: 11px;
                }
                QPushButton:hover {
                    background-color: #FFF59D;
                    border-color: #ff9800;
                }
            """)
            self.complete_btn.setText("○")
    
    def mouseDoubleClickEvent(self, event):
        if self.on_edit:
            self.on_edit(self.task_data['id'])
    
    def on_complete_clicked(self):
        current_status = self.task_data.get('status', 'in_progress')
        new_status = 'done' if current_status != 'done' else 'in_progress'
        
        self.task_data['status'] = new_status
        self.update_style()
        
        if self.on_status_changed:
            self.on_status_changed(self.task_data['id'], new_status == 'done')
    
    def on_delete_clicked(self):
        if self.on_delete:
            self.on_delete(self.task_data['id'])