import json
import csv
import pickle
from datetime import datetime
from enum import Enum
from dataclasses import dataclass

# ==========================================
# БАЗОВІ СУТНОСТІ
# ==========================================
class PrecipitationType(Enum):
    RAIN = "Дощ 🌧️"
    SNOW = "Сніг ❄️"
    CLEAR = "Ясно ☀️"

@dataclass
class WeatherRecord:
    date: datetime
    temperature: float
    precipitation: PrecipitationType

# ==========================================
# КЛАС-МЕНЕДЖЕР (З методами збереження)
# ==========================================
class MeteoStation:
    def __init__(self):
        self.name = "Unknown"
        self._records = []
        self.config = {}

    # --- 1. Завантаження налаштувань (JSON) ---
    def load_config(self, filepath="config.json"):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
            self.name = self.config.get("station_name", "Default Station")
            print(f"[System] Налаштування завантажено. Станція: {self.name}")
            print(f"[System] Ліміт спеки встановлено на: {self.config.get('temp_threshold_high')}°C")
        except FileNotFoundError:
            print("[Error] Файл config.json не знайдено! Використовуються стандартні налаштування.")

    # --- 2. Збереження всього стану системи (Pickle) ---
    def save_system_state(self, filepath="meteo_backup.pkl"):
        with open(filepath, 'wb') as f:
            pickle.dump(self._records, f)
        print("\n[System] 💾 Стан системи успішно законсервовано у бінарний файл (pickle).")

    def load_system_state(self, filepath="meteo_backup.pkl"):
        try:
            with open(filepath, 'rb') as f:
                self._records = pickle.load(f)
            print(f"[System] 🔄 Відновлено об'єктів з бекапу: {len(self._records)}")
        except FileNotFoundError:
            print("[System] Файл резервної копії не знайдено. База даних порожня.")

    # --- 3. Експорт табличного звіту (CSV) ---
    def export_csv_report(self):
        # Беремо назву файлу з конфігурації
        filepath = self.config.get("export_filename", "default_report.csv")
        
        # Використовуємо utf-16 та табуляцію, щоб Excel легко прочитав українські літери та емодзі
        with open(filepath, 'w', newline='', encoding='utf-16') as f:
            writer = csv.writer(f, delimiter='\t')
            # Записуємо заголовки колонок
            writer.writerow(['Дата виміру', 'Температура (°C)', 'Тип опадів']) 
            
            # Записуємо самі дані
            for r in self._records:
                writer.writerow([r.date.strftime("%d.%m.%Y"), r.temperature, r.precipitation.value])
                
        print(f"[System] 📊 Звіт успішно експортовано у файл: {filepath}")

    def add_record(self, record: WeatherRecord):
        self._records.append(record)

# ==========================================
# БЛОК ДЕМОНСТРАЦІЇ
# ==========================================
if __name__ == "__main__":
    print("=== Демонстрація Лабораторної №6 (Персистентність даних) ===\n")
    
    manager = MeteoStation()
    
    # Крок 1: Читаємо налаштування з JSON
    manager.load_config()
    
    # Крок 2: Спроба відновити дані з минулого запуску (Pickle)
    manager.load_system_state()
    
    # Якщо після відновлення база порожня (це перший запуск програми)
    if len(manager._records) == 0:
        print("\n[!] Додаємо нові тестові дані...")
        manager.add_record(WeatherRecord(datetime(2026, 1, 10), -5.0, PrecipitationType.SNOW))
        manager.add_record(WeatherRecord(datetime(2026, 5, 20), 22.0, PrecipitationType.CLEAR))
        manager.add_record(WeatherRecord(datetime(2026, 10, 5), 12.0, PrecipitationType.RAIN))
        
        # Консервуємо стан, щоб при наступному запуску дані відновилися
        manager.save_system_state()
    else:
        # Якщо дані відновилися (це другий запуск програми)
        print("\n[!] Дані успішно відновлені з минулого сеансу! Ось вони:")
        for r in manager._records:
            print(f"  -> {r.date.strftime('%d.%m.%Y')} | {r.temperature}°C | {r.precipitation.name}")
            
    # Крок 3: Експорт даних у CSV для Excel
    print()
    manager.export_csv_report()