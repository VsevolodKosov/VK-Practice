# Система мониторинга портов на базе Masscan

## Описание

Полнофункциональное решение для многопоточного сканирования IP-адресов, обнаружения открытых портов, определения сервисов через анализ баннеров и отправки уведомлений о новых угрозах.

## Компоненты системы

### 1. `port_scanner.py` - Основной модуль
Содержит все классы и логику:

- **PortScanner**: Сканирование портов с помощью Masscan
  - Поддержка асинхронного выполнения
  - Banner grabbing (получение идентификационных данных сервиса)
  - Анализ открытых портов

- **BannerAnalyzer**: Определение типа сервиса
  - Регулярные выражения для распознавания
  - Fallback угадывание по номеру порта
  - Уровни уверенности

- **DataManager**: Управление историческими данными
  - Сохранение результатов в JSON
  - Сравнение с предыдущими сканами
  - Логирование оповещений

- **NotificationManager**: Отправка уведомлений
  - Email поддержка (SMTP)
  - Telegram интеграция
  - Легко расширяемая архитектура

- **PortMonitoringSystem**: Главная система
  - Координация всех компонентов
  - Периодическое сканирование
  - Обработка ошибок

### 2. `config.json` - Конфигурационный файл
Содержит все настройки без необходимости изменять код:

```json
{
  "scanner": {
    "ports": "1-65535",      // Диапазон портов для сканирования
    "rate": "5000"           // Скорость сканирования (пакеты/сек)
  },
  "scan_ranges": [           // IP диапазоны для сканирования
    "192.168.1.0/24",
    "10.0.0.0/8"
  ],
  "email": {
    "enabled": true,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "from": "your_email@gmail.com",
    "to": "recipient@gmail.com",
    "username": "your_email@gmail.com",
    "password": "your_app_password"
  },
  "telegram": {
    "enabled": false,
    "bot_token": "YOUR_BOT_TOKEN",
    "chat_id": "YOUR_CHAT_ID"
  }
}
```

## Установка

### 1. Установка Masscan

**На Linux (Ubuntu/Debian):**
```bash
sudo apt-get install git make gcc libpcap-dev
git clone https://github.com/robertdavidgraham/masscan
cd masscan
make
sudo make install
```

**На macOS:**
```bash
brew install masscan
```

**На Windows (WSL2 рекомендуется):**
```bash
# Установить WSL2
# В WSL терминале выполнить команды для Linux
```

### 2. Установка Python зависимостей

```bash
# Создать виртуальное окружение
python -m venv venv

# Активировать окружение
# На Linux/macOS:
source venv/bin/activate
# На Windows:
venv\Scripts\activate

# Установить зависимости (для Email достаточно встроенных библиотек)
# Для Telegram нужно:
pip install requests
```

## Конфигурация

### Email конфигурация (Gmail пример)

1. Включить 2-факторную аутентификацию в Google Account
2. Создать App Password: https://myaccount.google.com/apppasswords
3. В `config.json` указать:
   ```json
   "email": {
     "enabled": true,
     "from": "your_email@gmail.com",
     "username": "your_email@gmail.com",
     "password": "xxxxxxxxxxxxxxxx"  // App Password (16 символов)
   }
   ```

### Telegram конфигурация

1. Создать бота у @BotFather в Telegram
2. Получить Chat ID (отправить /start своему боту и узнать ID)
3. В `config.json` указать:
   ```json
   "telegram": {
     "enabled": true,
     "bot_token": "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11",
     "chat_id": "123456789"
   }
   ```

## Использование

### Запуск одноразового сканирования

```bash
python port_scanner.py
```

### Запуск периодического сканирования

Отредактировать `port_scanner.py` последнюю строку или создать `run_scheduled.py`:

```python
import asyncio
from port_scanner import PortMonitoringSystem

async def main():
    system = PortMonitoringSystem("config.json")
    # Сканирование каждые 60 минут
    await system.run_scheduled(interval_minutes=60)

if __name__ == "__main__":
    asyncio.run(main())
```

Затем запустить:
```bash
python run_scheduled.py
```

## Вывод и результаты

### Логирование

Все события логируются в `scanner.log` и выводятся на консоль:

```
2024-05-03 10:00:01,234 - INFO - Masscan найден
2024-05-03 10:00:02,456 - INFO - Начинаю сканирование: 192.168.1.0/24
2024-05-03 10:00:05,789 - INFO - Найдено 15 открытых портов
2024-05-03 10:00:06,123 - WARNING - ALERT: Обнаружен новый открытый порт 8080 на 192.168.1.100
2024-05-03 10:00:07,456 - INFO - Email отправлена
2024-05-03 10:00:08,789 - INFO - Telegram оповещение отправлено
```

### Хранимые данные

Результаты сохраняются в директории `scan_data/`:

1. **port_history.json** - История обнаруженных портов:
   ```json
   {
     "192.168.1.10": {
       "first_seen": "2024-05-03T10:00:00",
       "ports": [22, 80, 443, 8080],
       "services": {
         "22": {
           "service": "ssh",
           "banner": "SSH-2.0-OpenSSH_7.4",
           "last_seen": "2024-05-03T10:00:00"
         }
       }
     }
   }
   ```

2. **alerts.json** - Все регистрируемые оповещения:
   ```json
   [
     {
       "threat_id": "192.168.1.10:8080_1714729200",
       "ip": "192.168.1.10",
       "port": 8080,
       "service": "http",
       "alert_type": "new_port",
       "timestamp": "2024-05-03T10:00:00",
       "description": "Обнаружен новый открытый порт 8080 на 192.168.1.10"
     }
   ]
   ```

## Расширенные возможности

### Оптимизация скорости

В `config.json`:
```json
"scanner": {
  "ports": "80,443,22,8080",  // Только критические порты
  "rate": "10000"              // Выше скорость (оборотов/сек)
}
```

### Специальные диапазоны

**ASN диапазоны** (пример AS16509 = AWS):
```json
"scan_ranges": [
  "52.0.0.0/8",     // AWS
  "104.16.0.0/13"   // Cloudflare
]
```

**Специфические подсети**:
```json
"scan_ranges": [
  "192.168.0.0/16",
  "10.0.0.0/8",
  "172.16.0.0/12"   // Private IP ranges (RFC 1918)
]
```

## Архитектурные особенности

### 1. Асинхронность
- Использование `asyncio` для параллельного выполнения
- Одновременный banner grabbing для всех портов
- Неблокирующее выполнение уведомлений

### 2. Объектно-ориентированный подход
- Модельные классы (`OpenPort`, `ThreatAlert`)
- Разделение ответственности (классы для разных компонентов)
- Легко расширяемая архитектура

### 3. Обработка ошибок
- Graceful fallback при ошибках banner grabbing
- Валидация конфигурации
- Логирование всех ошибок

### 4. Гибкая конфигурация
- Изменение параметров без редактирования кода
- Environment-based конфигурация возможна
- JSON формат для удобства

## Безопасность

⚠️ **Важно:**

1. **Не коммитить пароли**
   ```bash
   echo "config.json" >> .gitignore
   ```

2. **Правильные разрешения**
   ```bash
   chmod 600 config.json
   ```

3. **HTTPS для Telegram**
   - Все запросы к Telegram API шифруются

4. **SMTP TLS**
   - Email отправляется с шифрованием (STARTTLS)

## Мониторинг

Рекомендуется использовать системные инструменты для мониторинга:

**Linux (systemd):**
```ini
[Unit]
Description=Port Monitoring System
After=network.target

[Service]
Type=simple
User=monitor
WorkingDirectory=/home/monitor/port-scanner
ExecStart=/home/monitor/port-scanner/venv/bin/python run_scheduled.py
Restart=on-failure
RestartSec=300

[Install]
WantedBy=multi-user.target
```

## Возможные доработки

1. **CVE проверка** - Интеграция с Vulners API
2. **Веб-дашборд** - Flask приложение для визуализации
3. **Slack интеграция** - Отправка в Slack
4. **Nmap интеграция** - Дополнительная валидация
5. **Геолокация** - IP геолокация для портов
6. **ML аналитика** - Обнаружение аномалий

## Лицензия

MIT

## Автор

Разработано как система мониторинга безопасности сети.

## Поддержка

Для проблем и предложений:
1. Проверить `scanner.log` для деталей ошибок
2. Убедиться что Masscan установлен: `masscan --version`
3. Проверить конфигурацию в `config.json`
4. Убедиться в наличии прав администратора для сканирования
