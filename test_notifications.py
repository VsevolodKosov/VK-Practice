# test_notifications.py
import asyncio
import json
from port_scanner import ThreatAlert, NotificationManager

async def test_notifications():
    # Загрузить конфиг
    with open("config.json", "r") as f:
        config = json.load(f)
    
    # Создать менеджер уведомлений
    notifier = NotificationManager(config)
    
    # Создать тестовое оповещение
    alert = ThreatAlert(
        threat_id="test_123",
        ip="192.168.1.100",
        port=8080,
        service="http",
        alert_type="new_port",
        description="Тестовое оповещение"
    )
    
    print("📨 Тестирование отправки оповещений...")
    print(f"Оповещение: {alert.ip}:{alert.port}")
    print()
    
    # Проверить Email (если включен)
    if config["email"]["enabled"]:
        print("📧 Попытка отправить Email...")
        try:
            await notifier._send_email(alert)
            print("✅ Email отправлен успешно!")
        except Exception as e:
            print(f"❌ Ошибка Email: {e}")
    else:
        print("⏭️  Email отключен в конфигурации")
    
    print()
    
    # Проверить Telegram (если включен)
    if config["telegram"]["enabled"]:
        print("📱 Попытка отправить Telegram...")
        try:
            await notifier._send_telegram(alert)
            print("✅ Telegram отправлен успешно!")
        except Exception as e:
            print(f"❌ Ошибка Telegram: {e}")
    else:
        print("⏭️  Telegram отключен в конфигурации")
    
    print()
    print("✅ Все тесты уведомлений завершены!")

asyncio.run(test_notifications())
