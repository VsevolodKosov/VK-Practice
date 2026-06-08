#!/usr/bin/env python3
"""
Периодическое сканирование портов с интервалом
Запуск: python run_scheduled.py
"""

import asyncio
import sys
from port_scanner import PortMonitoringSystem
import logging

logger = logging.getLogger(__name__)


async def main():
    """
    Запускает периодическое сканирование портов
    
    Сканирование будет повторяться каждый интервал времени
    Нажмите Ctrl+C для остановки
    """
    try:
        system = PortMonitoringSystem("config.json")
        
        # Интервал сканирования в минутах
        # Измените на нужный вам интервал
        interval_minutes = 60
        
        print(f"Запуск периодического сканирования каждые {interval_minutes} минут")
        print("Нажмите Ctrl+C для остановки")
        
        await system.run_scheduled(interval_minutes=interval_minutes)
    
    except FileNotFoundError:
        print("Ошибка: config.json не найден!")
        print("Убедитесь что файл конфигурации находится в текущей директории")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nСканирование остановлено пользователем")
        sys.exit(0)
    except Exception as e:
        print(f"Критическая ошибка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
