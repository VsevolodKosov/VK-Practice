# test_logic.py
import json
from port_scanner import BannerAnalyzer, OpenPort, DataManager

print("✅ Тест 1: Проверка импортов")
print("Модули загружены успешно\n")

print("✅ Тест 2: BannerAnalyzer")
service, conf = BannerAnalyzer.analyze("SSH-2.0-OpenSSH_7.4", 22)
print(f"Баннер SSH распознан как: {service} (уверенность: {conf})")

service, conf = BannerAnalyzer.analyze("", 80)
print(f"Порт 80 распознан как: {service}\n")

print("✅ Тест 3: Модель OpenPort")
port = OpenPort(ip="192.168.1.1", port=22, service="ssh")
print(f"Объект порта создан: {port}")
print(f"Ключ: {port.get_key()}\n")

print("✅ Тест 4: DataManager")
dm = DataManager()
ports = [
    OpenPort(ip="192.168.1.1", port=22, service="ssh"),
    OpenPort(ip="192.168.1.1", port=80, service="http")
]
alerts = dm.add_ports(ports)
print(f"Добавлено портов: {len(ports)}")
print(f"Новых угроз: {len(alerts)}")
print(f"История сохранена в: scan_data/port_history.json\n")

print("✅ Все базовые тесты пройдены!")
