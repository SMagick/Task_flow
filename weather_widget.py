import requests
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, 
    QPushButton
)
from PyQt6.QtCore import QTimer, Qt, pyqtSignal
from datetime import datetime


class WeatherWidget(QWidget):
    """Виджет погоды"""
    
    weather_updated = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.temperature = "--"
        self.condition = "--"
        self.wind_speed = "--"
        
        self.setup_ui()
        
        QTimer.singleShot(1000, self.update_weather)
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_weather)
        self.timer.start(1800000) 
    
    def setup_ui(self):
        self.setFixedHeight(80)
        self.setMinimumWidth(220)
        
        self.setStyleSheet("""
            WeatherWidget {
                background-color: #3D3D3D;
                border: 1px solid #555;
                border-radius: 10px;
            }
            QLabel {
                color: #E0E0E0;
            }
            QLabel#temp_label {
                font-size: 16px;
                font-weight: bold;
                color: #E65100;
            }
            QLabel#condition_label {
                font-size: 10px;
                color: #B0B0B0;
            }
            QLabel#details_label {
                font-size: 9px;
                color: #888;
            }
            QPushButton {
                background-color: transparent;
                border: none;
                font-size: 12px;
                color: #E65100;
            }
            QPushButton:hover {
                color: #BF360C;
            }
        """)
        
        layout = QHBoxLayout()
        layout.setContentsMargins(8, 5, 8, 5)
        layout.setSpacing(8)
        
        self.icon_label = QLabel("🌤️")
        self.icon_label.setStyleSheet("font-size: 22px;")
        layout.addWidget(self.icon_label)
        
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)
        
        self.temp_label = QLabel("--°C")
        self.temp_label.setObjectName("temp_label")
        info_layout.addWidget(self.temp_label)
        
        self.condition_label = QLabel("Загрузка...")
        self.condition_label.setObjectName("condition_label")
        info_layout.addWidget(self.condition_label)
        
        self.details_label = QLabel("💨 -- м/с")
        self.details_label.setObjectName("details_label")
        info_layout.addWidget(self.details_label)
        
        layout.addLayout(info_layout)
        
        self.refresh_btn = QPushButton("🔄")
        self.refresh_btn.setToolTip("Обновить погоду")
        self.refresh_btn.setFixedSize(25, 25)
        self.refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.refresh_btn.clicked.connect(self.update_weather)  # Изменено: теперь вызывает update_weather напрямую
        layout.addWidget(self.refresh_btn)
        
        self.setLayout(layout)
    
    def update_weather(self):
        """Обновить погоду (с несколькими источниками)"""
        self.refresh_btn.setEnabled(False)
        self.refresh_btn.setText("⏳")
        
        success = self.get_weather_openmeteo()
        
        if not success:
            success = self.get_weather_wttr()
        
        self.refresh_btn.setEnabled(True)
        self.refresh_btn.setText("🔄")
        
        if not success:
            self.show_error("Нет соединения")
            self.weather_updated.emit("Ошибка: не удалось загрузить погоду")
    
    def get_weather_openmeteo(self):
        """Получить погоду через Open-Meteo API"""
        try:
            url = "https://api.open-meteo.com/v1/forecast"
            params = {
                "latitude": 55.0415,
                "longitude": 82.9346,
                "current_weather": "true",
                "timezone": "auto"
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                current = data.get("current_weather", {})
                
                temp = current.get("temperature", "--")
                wind = current.get("windspeed", "--")
                weather_code = current.get("weathercode", 0)
                
                condition, icon = self.get_weather_description(weather_code)
                
                self.update_display(temp, condition, wind, icon)
                return True
        except Exception as e:
            print(f"Open-Meteo error: {e}")
        
        return False
    
    def get_weather_wttr(self):
        """Получить погоду через wttr.in (альтернативный API)"""
        try:
            url = "https://wttr.in/Novosibirsk?format=%t+%w+%c"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.text.strip()
                parts = data.split()
                
                temp = parts[0] if len(parts) > 0 else "--"
                wind = parts[1] if len(parts) > 1 else "--"
                condition = parts[2] if len(parts) > 2 else ""
                
                icon = self.get_icon_from_symbol(condition)
                condition_text = self.get_condition_from_symbol(condition)
                
                self.update_display(temp, condition_text, wind.replace("km/h", "м/с"), icon)
                return True
        except Exception as e:
            print(f"wttr.in error: {e}")
        
        return False
    
    def get_icon_from_symbol(self, symbol):
        """Преобразовать символ погоды в эмодзи"""
        icons = {
            "☀️": "☀️", "🌤️": "🌤️", "⛅": "⛅", "☁️": "☁️",
            "🌧️": "🌧️", "⛈️": "⛈️", "❄️": "❄️", "🌫️": "🌫️",
            "🌈": "🌈", "🌪️": "🌪️", "☃️": "☃️"
        }
        return icons.get(symbol, "🌡️")
    
    def get_condition_from_symbol(self, symbol):
        """Преобразовать символ погоды в текст"""
        conditions = {
            "☀️": "Ясно", "🌤️": "Переменная облачность", "⛅": "Облачно",
            "☁️": "Пасмурно", "🌧️": "Дождь", "⛈️": "Гроза",
            "❄️": "Снег", "🌫️": "Туман", "🌈": "Радуга",
            "🌪️": "Шторм", "☃️": "Снегопад"
        }
        return conditions.get(symbol, "Облачно")
    
    def update_display(self, temp, condition, wind, icon):
        """Обновить отображение погоды"""
        try:
            temp_clean = temp.replace("+", "").replace("°C", "").strip()
            self.temp_label.setText(f"{temp_clean}°C")
        except:
            self.temp_label.setText(f"{temp}")
        
        self.condition_label.setText(condition)
        self.details_label.setText(f"💨 {wind}")
        self.icon_label.setText(icon)
        
        current_time = datetime.now().strftime("%H:%M:%S")
        self.setToolTip(f"Новосибирск\n{condition}\nТемпература: {temp}\nВетер: {wind}\nОбновлено: {current_time}")
        
        self.weather_updated.emit(f"Погода обновлена: {temp}, {condition}")
    
    def get_weather_description(self, code):
        """Код погоды Open-Meteo в описание"""
        codes = {
            0: ("Ясно", "☀️"),
            1: ("Преимущественно ясно", "🌤️"),
            2: ("Переменная облачность", "⛅"),
            3: ("Пасмурно", "☁️"),
            45: ("Туман", "🌫️"),
            48: ("Туман", "🌫️"),
            51: ("Морось", "🌧️"),
            53: ("Морось", "🌧️"),
            55: ("Морось", "🌧️"),
            61: ("Дождь", "🌧️"),
            63: ("Дождь", "🌧️"),
            65: ("Дождь", "🌧️"),
            71: ("Снег", "❄️"),
            73: ("Снег", "❄️"),
            75: ("Снег", "❄️"),
            80: ("Ливень", "🌧️"),
            81: ("Ливень", "🌧️"),
            82: ("Ливень", "🌧️"),
            95: ("Гроза", "⛈️"),
            96: ("Гроза", "⛈️"),
            99: ("Гроза", "⛈️"),
        }
        return codes.get(code, ("Облачно", "☁️"))
    
    def show_error(self, error_msg="Ошибка"):
        """Показать ошибку в виджете"""
        self.temp_label.setText("--°C")
        self.condition_label.setText(error_msg)
        self.details_label.setText("💨 -- м/с")
        self.icon_label.setText("⚠️")
        self.setToolTip(f"Не удалось загрузить погоду.\n{error_msg}\nПроверьте интернет-соединение.")