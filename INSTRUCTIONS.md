# 📚 ПОЛНЫЕ ИНСТРУКЦИИ - Система мониторинга портов

**Дата:** 3 мая 2026  
**Версия:** 1.0.0  
**Статус:** ✅ Production Ready

---

## 📖 Оглавление

1. [Введение](#введение)
2. [Быстрый старт](#быстрый-старт)
3. [Требования](#требования)
4. [Установка](#установка)
5. [Конфигурация](#конфигурация)
6. [Использование](#использование)
7. [Тестирование](#тестирование)
8. [Развертывание](#развертывание)
9. [Примеры конфигураций](#примеры-конфигураций)
10. [Расширения](#расширения)
11. [Troubleshooting](#troubleshooting)

---

## Введение

Система мониторинга портов на базе Masscan для:
- ✅ Многопоточного сканирования IP-адресов
- ✅ Определения открытых портов
- ✅ Анализа баннеров для определения сервисов
- ✅ Отслеживания новых портов и угроз
- ✅ Отправки уведомлений (Email, Telegram)

**Ключевые возможности:**
- Асинхронная обработка
- ООП архитектура
- Конфигурируемость без редактирования кода
- Полное логирование
- Сохранение истории в JSON

---

## Быстрый старт

### За 5 минут

```bash
# 1. Перейти в директорию проекта
cd c:\Users\Всеволод\Desktop\VK

# 2. Создать виртуальное окружение
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Отредактировать конфиг
notepad config.json

# 5. Тестирование
python test_logic.py
python test_notifications.py

# 6. Готово!
```

---

## Требования

### Минимальные требования

| Компонент | Версия | Обязательное |
|-----------|--------|-------------|
| Python | 3.7+ | ✅ Да |
| Masscan | Latest | ✅ Да |
| pip | 20+ | ✅ Да |
| Git | Latest | ❌ Опционально |

### Требования для конкретной ОС

**Linux (Ubuntu/Debian):**
```bash
- Python3
- Python3-pip
- libpcap-dev (для Masscan)
- sudo доступ
```

**macOS:**
```bash
- Python 3.7+
- Homebrew
- XCode Command Line Tools
```

**Windows:**
```bash
- Python 3.7+
- WSL2 (для Masscan)
- или Windows Terminal
```

### Дополнительные требования для продакшена

```bash
- 2+ GB оперативной памяти
- Быстрое интернет соединение (10+ Mbps)
- Административные права
- Email аккаунт (для уведомлений)
```

---

## Установка

### Этап 1: Установка Python зависимостей

#### На Windows

```powershell
# 1. Проверить Python
python --version  # Должно вывести 3.7+

# 2. Создать виртуальное окружение
python -m venv venv

# 3. Активировать окружение
.\venv\Scripts\Activate.ps1

# 4. Обновить pip
python -m pip install --upgrade pip

# 5. Установить зависимости
pip install -r requirements.txt

# Для Telegram (опционально)
pip install requests
```

#### На Linux

```bash
# 1. Проверить Python
python3 --version  # Должно вывести 3.7+

# 2. Установить системные зависимости
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv libpcap-dev

# 3. Создать виртуальное окружение
python3 -m venv venv

# 4. Активировать окружение
source venv/bin/activate

# 5. Установить зависимости
pip install -r requirements.txt
pip install requests
```

#### На macOS

```bash
# 1. Проверить Python
python3 --version

# 2. Установить зависимости (если нужны)
brew install python3 libpcap

# 3. Создать виртуальное окружение
python3 -m venv venv

# 4. Активировать окружение
source venv/bin/activate

# 5. Установить зависимости
pip install -r requirements.txt
```

### Этап 2: Установка Masscan

#### На Linux (Ubuntu/Debian)

```bash
# 1. Установить зависимости
sudo apt-get install -y git build-essential libpcap-dev

# 2. Клонировать репозиторий
git clone https://github.com/robertdavidgraham/masscan
cd masscan

# 3. Собрать и установить
make
sudo make install

# 4. Проверить установку
masscan --version  # Должно вывести версию

# 5. Вернуться в проект
cd ../
```

#### На macOS

```bash
# Самый простой способ - через Homebrew
brew install masscan

# Проверить установку
masscan --version
```

#### На Windows

**Вариант 1: WSL2 (Рекомендуется)**

```powershell
# 1. В PowerShell (администратор)
wsl --install
wsl --set-default-version 2

# 2. Перезагрузить компьютер

# 3. Установить Ubuntu в WSL
wsl --install -d Ubuntu-22.04

# 4. В WSL терминале (следовать инструкциям Linux выше)
sudo apt-get install masscan
```

**Вариант 2: Native Windows (сложнее)**

- Скачать с https://github.com/robertdavidgraham/masscan/releases
- Скомпилировать или использовать готовый exe
- Добавить в PATH

---

## Конфигурация

### Основной конфигурационный файл: config.json

**Расположение:** `config.json` в корневой директории проекта

**Структура:**

```json
{
  "scanner": {
    "ports": "1-65535",      // Диапазон портов
    "rate": "5000"           // Скорость (пакеты/сек)
  },
  "scan_ranges": [           // IP диапазоны для сканирования
    "192.168.1.0/24",
    "10.0.0.0/8"
  ],
  "email": {                 // Email уведомления
    "enabled": true,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "from": "your_email@gmail.com",
    "to": "recipient@gmail.com",
    "username": "your_email@gmail.com",
    "password": "your_app_password"
  },
  "telegram": {              // Telegram уведомления
    "enabled": false,
    "bot_token": "YOUR_BOT_TOKEN",
    "chat_id": "YOUR_CHAT_ID"
  }
}
```

### Конфигурирование Email

#### Gmail (Google Account)

```json
{
  "email": {
    "enabled": true,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "from": "your_email@gmail.com",
    "to": "recipient@gmail.com",
    "username": "your_email@gmail.com",
    "password": "XXXX XXXX XXXX XXXX"
  }
}
```

**Шаги:**

1. Включить 2-факторную аутентификацию: https://support.google.com/accounts/answer/185839
2. Создать App Password: https://myaccount.google.com/apppasswords
3. Выбрать "Mail" и "Windows Computer"
4. Google выдаст 16-символный пароль - скопировать в config.json
5. Использовать `your_email@gmail.com` как username

#### Outlook/Office365

```json
{
  "email": {
    "enabled": true,
    "smtp_server": "smtp.office365.com",
    "smtp_port": 587,
    "from": "email@company.onmicrosoft.com",
    "to": "recipient@company.com",
    "username": "email@company.onmicrosoft.com",
    "password": "your_password"
  }
}
```

#### Яндекс.Почта

```json
{
  "email": {
    "enabled": true,
    "smtp_server": "smtp.yandex.ru",
    "smtp_port": 465,
    "from": "your_email@yandex.ru",
    "to": "recipient@yandex.ru",
    "username": "your_email@yandex.ru",
    "password": "your_password"
  }
}
```

#### Mail.ru

```json
{
  "email": {
    "enabled": true,
    "smtp_server": "smtp.mail.ru",
    "smtp_port": 465,
    "from": "your_email@mail.ru",
    "to": "recipient@mail.ru",
    "username": "your_email@mail.ru",
    "password": "your_password"
  }
}
```

### Конфигурирование Telegram

**Шаги:**

1. **Создать бота:**
   - Найти @BotFather в Telegram
   - Отправить /newbot
   - Следовать инструкциям
   - Получить Bot Token (выглядит как `123456:ABC-DEF...`)

2. **Получить Chat ID:**
   - Отправить любое сообщение своему боту
   - Выполнить команду (в браузере или curl):
     ```
     https://api.telegram.org/bot123456:ABC-DEF.../getUpdates
     ```
   - Найти `"chat":{"id": 123456789}` - это Chat ID

3. **Добавить в config.json:**
   ```json
   {
     "telegram": {
       "enabled": true,
       "bot_token": "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11",
       "chat_id": "123456789"
     }
   }
   ```

### Параметры сканирования

#### Скорость сканирования (rate)

| Значение | Скорость | Рекомендуемое использование |
|----------|----------|---------------------------|
| 100-1,000 | Очень медленно | Детальный анализ |
| 1,000-5,000 | Медленно | Локальные сети, офис |
| 5,000-20,000 | Средне | Стандартное сканирование |
| 20,000-50,000 | Быстро | Большие сети |
| 50,000+ | Очень быстро | Максимальная скорость |

```json
{
  "scanner": {
    "rate": "5000"  // Рекомендуемое значение
  }
}
```

#### Диапазоны портов

**Все порты:**
```json
{"scanner": {"ports": "1-65535"}}
```

**Только популярные:**
```json
{"scanner": {"ports": "20-23,53,80,110,143,443,445,3306,3389,5432,5984,6379,8000,8080,8443,9200,27017"}}
```

**Только веб-сервисы:**
```json
{"scanner": {"ports": "80,443,8000,8080,8443"}}
```

**Конкретные порты:**
```json
{"scanner": {"ports": "22,80,443"}}
```

#### IP диапазоны (CIDR нотация)

```json
{
  "scan_ranges": [
    "192.168.1.0/24",      // 256 адресов (типичная офисная сеть)
    "10.0.0.0/8",          // 16M адресов (весь класс А)
    "172.16.0.0/12",       // 1M адресов (класс В)
    "192.168.0.0/16",      // 65K адресов (весь класс С)
    "127.0.0.1",           // Один адрес (тестирование)
    "52.0.0.0/8"           // AWS диапазон
  ]
}
```

---

## Использование

### Основной запуск

#### Одноразовое сканирование

```bash
# Linux/macOS
sudo python3 port_scanner.py

# Windows (в WSL)
wsl -d Ubuntu-22.04 bash -c "cd ~/port-scanner && sudo python3 port_scanner.py"

# или просто Python (без Masscan)
python port_scanner.py
```

**Что происходит:**
1. Загружается конфиг из config.json
2. Проверяется установка Masscan
3. Для каждого диапазона IP:
   - Запускается сканирование
   - Получаются баннеры
   - Определяются сервисы
   - Сравнивается с историей
   - Отправляются уведомления
4. Результаты сохраняются

#### Периодическое сканирование

```bash
# Linux/macOS
sudo python3 run_scheduled.py

# Windows
python run_scheduled.py
```

**Параметры:** Отредактировать `run_scheduled.py`:

```python
interval_minutes = 60  # Сканирование каждый час
# или
interval_minutes = 1440  # Сканирование один раз в день
```

### Просмотр результатов

#### Логи приложения

```bash
# Последние 20 строк
tail -f scanner.log

# На Windows
Get-Content scanner.log -Tail 20

# Все логи
cat scanner.log
```

#### История портов

```bash
# Просмотр JSON
cat scan_data/port_history.json

# На Windows
type scan_data\port_history.json

# Красивый вывод на Windows
cat scan_data/port_history.json | ConvertFrom-Json | Format-List
```

#### Список оповещений

```bash
# Все оповещения
cat scan_data/alerts.json

# На Windows
type scan_data\alerts.json
```

### Интеграция с системой

#### Linux (systemd)

**Создать файл `/etc/systemd/system/port-scanner.service`:**

```ini
[Unit]
Description=Network Port Monitoring System
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=monitor
Group=monitor
WorkingDirectory=/home/monitor/port-scanner
Environment="PATH=/home/monitor/port-scanner/venv/bin"
ExecStart=/home/monitor/port-scanner/venv/bin/python3 run_scheduled.py
Restart=on-failure
RestartSec=300
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

**Активировать:**

```bash
sudo systemctl daemon-reload
sudo systemctl enable port-scanner
sudo systemctl start port-scanner

# Проверить статус
sudo systemctl status port-scanner

# Просмотр логов
sudo journalctl -u port-scanner -f
```

#### Windows (Task Scheduler)

1. Открыть Task Scheduler
2. Create Basic Task
3. Имя: "Port Scanner"
4. Trigger: Daily at 2:00 AM
5. Action: 
   - Program: `C:\path\to\python.exe`
   - Arguments: `C:\path\to\run_scheduled.py`
   - Start in: `C:\path\to\`
6. Options: "Run with highest privileges"

#### macOS (LaunchAgent)

**Создать `~/Library/LaunchAgents/com.portscanner.plist`:**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" 
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.portscanner.monitor</string>
    <key>ProgramArguments</key>
    <array>
        <string>/Users/USERNAME/port-scanner/venv/bin/python3</string>
        <string>/Users/USERNAME/port-scanner/run_scheduled.py</string>
    </array>
    <key>WorkingDirectory</key>
    <string>/Users/USERNAME/port-scanner</string>
    <key>StartInterval</key>
    <integer>3600</integer>
    <key>StandardOutPath</key>
    <string>/Users/USERNAME/port-scanner/launch.log</string>
    <key>StandardErrorPath</key>
    <string>/Users/USERNAME/port-scanner/launch.log</string>
</dict>
</plist>
```

**Активировать:**

```bash
launchctl load ~/Library/LaunchAgents/com.portscanner.plist
```

---

## Тестирование

### Тест 1: Проверка импортов

```bash
python test_logic.py
```

**Ожидаемый результат:**
```
✅ Тест 1: Проверка импортов
Модули загружены успешно

✅ Тест 2: BannerAnalyzer
Баннер SSH распознан как: ssh (уверенность: high)
Порт 80 распознан как: http

✅ Тест 3: Модель OpenPort
Объект порта создан: OpenPort(...)
Ключ: 192.168.1.1:22

✅ Тест 4: DataManager
Добавлено портов: 2
Новых угроз: 2

✅ Все базовые тесты пройдены!
```

### Тест 2: Проверка уведомлений

```bash
python test_notifications.py
```

**Ожидаемый результат:**
```
📨 Тестирование отправки оповещений...
Оповещение: 192.168.1.100:8080

📧 Попытка отправить Email...
✅ Email отправлен успешно!

⏭️  Telegram отключен в конфигурации

✅ Все тесты уведомлений завершены!
```

### Тест 3: Валидация конфигурации

```bash
# Linux/macOS
python -c "import json; json.load(open('config.json')); print('✅ config.json валиден')"

# Windows
python -c "import json; json.load(open('config.json')); print('Validieren OK')"
```

### Тест 4: Проверка синтаксиса

```bash
python -m py_compile port_scanner.py
echo "✅ Синтаксис OK"
```

### Полный чек-лист перед использованием

- [ ] `python test_logic.py` прошел успешно
- [ ] `python test_notifications.py` прошел успешно
- [ ] `config.json` валиден
- [ ] Masscan установлен (`masscan --version`)
- [ ] Email параметры настроены (если использовать Email)
- [ ] Telegram токен получен (если использовать Telegram)
- [ ] IP диапазоны указаны в config.json
- [ ] Огораничения права доступа установлены

---

## Развертывание

### Docker развертывание

**Dockerfile:**

```dockerfile
FROM ubuntu:22.04

RUN apt-get update && apt-get install -y \
    python3 python3-pip python3-venv \
    git build-essential libpcap-dev sudo

RUN git clone https://github.com/robertdavidgraham/masscan && \
    cd masscan && make && make install

WORKDIR /app

COPY port_scanner.py run_scheduled.py config.json requirements.txt ./

RUN pip3 install -r requirements.txt && \
    mkdir -p scan_data

CMD ["python3", "run_scheduled.py"]
```

**Запуск:**

```bash
# Собрать
docker build -t port-scanner .

# Запустить
docker run -d \
  --name port-scanner \
  -v $(pwd)/config.json:/app/config.json \
  -v $(pwd)/scan_data:/app/scan_data \
  port-scanner

# Логи
docker logs -f port-scanner
```

### Облачные платформы

#### AWS EC2

1. Запустить Ubuntu 22.04 инстанс
2. Подключиться через SSH
3. Следовать инструкциям для Linux выше
4. Настроить systemd сервис

#### Azure VM

1. Создать виртуальную машину (Linux)
2. Открыть SSH доступ
3. Установить Masscan и Python
4. Развернуть приложение

#### DigitalOcean Droplet

1. Создать Droplet с Ubuntu 22.04
2. SSH доступ
3. Стандартная установка Linux

### Мониторинг в продакшене

**Рекомендуется использовать:**

```bash
# Systemd журналы
sudo journalctl -u port-scanner -f

# Мониторинг процесса
ps aux | grep port_scanner

# Проверка дискового пространства
df -h

# Проверка файлов
ls -lah scan_data/
```

---

## Примеры конфигураций

### Пример 1: Базовое сканирование локальной сети

```json
{
  "scanner": {
    "ports": "1-65535",
    "rate": "5000"
  },
  "scan_ranges": [
    "192.168.1.0/24"
  ],
  "email": {
    "enabled": true,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "from": "alert@example.com",
    "to": "admin@example.com",
    "username": "alert@example.com",
    "password": "app_password"
  },
  "telegram": {
    "enabled": false,
    "bot_token": "",
    "chat_id": ""
  }
}
```

### Пример 2: Высокоскоростное сканирование больших сетей

```json
{
  "scanner": {
    "ports": "1-65535",
    "rate": "50000"
  },
  "scan_ranges": [
    "10.0.0.0/8",
    "172.16.0.0/12",
    "192.168.0.0/16"
  ],
  "email": {
    "enabled": true,
    "smtp_server": "mail.company.com",
    "smtp_port": 587,
    "from": "portscanner@company.com",
    "to": "security-team@company.com",
    "username": "portscanner@company.com",
    "password": "secure_password"
  },
  "telegram": {
    "enabled": true,
    "bot_token": "123456:ABC-DEF1234...",
    "chat_id": "-987654321"
  }
}
```

### Пример 3: Только популярные порты (быстро)

```json
{
  "scanner": {
    "ports": "20-23,53,80,110,143,443,445,3306,3389,5432,6379,8080,9200,27017",
    "rate": "100000"
  },
  "scan_ranges": [
    "192.168.1.0/24"
  ],
  "email": {
    "enabled": true,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "from": "alert@example.com",
    "to": "admin@example.com",
    "username": "alert@example.com",
    "password": "app_password"
  },
  "telegram": {
    "enabled": false,
    "bot_token": "",
    "chat_id": ""
  }
}
```

### Пример 4: Только веб-сервисы

```json
{
  "scanner": {
    "ports": "80,443,8000,8080,8443",
    "rate": "10000"
  },
  "scan_ranges": [
    "192.168.0.0/16"
  ],
  "email": {
    "enabled": true,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "from": "alert@example.com",
    "to": "admin@example.com",
    "username": "alert@example.com",
    "password": "app_password"
  },
  "telegram": {
    "enabled": false,
    "bot_token": "",
    "chat_id": ""
  }
}
```

### Пример 5: AWS сканирование

```json
{
  "scanner": {
    "ports": "80,443",
    "rate": "5000"
  },
  "scan_ranges": [
    "52.0.0.0/8",
    "54.0.0.0/8"
  ],
  "email": {
    "enabled": true,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "from": "alert@company.com",
    "to": "ops@company.com",
    "username": "alert@company.com",
    "password": "app_password"
  },
  "telegram": {
    "enabled": true,
    "bot_token": "123456:ABC...",
    "chat_id": "123456789"
  }
}
```

---

## Расширения

### Добавление поддержки Slack

**Создать файл `slack_notifier.py`:**

```python
import requests
import logging

logger = logging.getLogger(__name__)

class SlackNotifier:
    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url
    
    async def send_alert(self, alert):
        payload = {
            "text": f"🚨 New Security Alert",
            "attachments": [
                {
                    "color": "danger",
                    "fields": [
                        {"title": "IP", "value": alert.ip, "short": True},
                        {"title": "Port", "value": alert.port, "short": True},
                        {"title": "Service", "value": alert.service, "short": True},
                        {"title": "Description", "value": alert.description}
                    ]
                }
            ]
        }
        
        try:
            response = requests.post(self.webhook_url, json=payload)
            if response.status_code == 200:
                logger.info("Slack alert sent")
        except Exception as e:
            logger.error(f"Slack error: {e}")
```

**Добавить в config.json:**

```json
{
  "slack": {
    "enabled": true,
    "webhook_url": "https://hooks.slack.com/services/YOUR/WEBHOOK/URL"
  }
}
```

### Добавление проверки CVE

**Создать файл `cve_checker.py`:**

```python
import requests
import logging

logger = logging.getLogger(__name__)

class CVEChecker:
    VULNERS_API = "https://vulners.com/api/v3/search/lucene/"
    
    async def check_service_cve(self, service_name: str, version: str = ""):
        try:
            query = f"{service_name}"
            if version:
                query += f" {version}"
            
            params = {
                'query': query,
                'limit': 10,
                'type': 'cve'
            }
            
            response = requests.get(self.VULNERS_API, params=params)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('data', {}).get('documents', [])
            
            return []
        except Exception as e:
            logger.error(f"CVE check error: {e}")
            return []
```

### Добавление веб-дашборда (Flask)

**Создать файл `app.py`:**

```python
from flask import Flask, render_template, jsonify
import json
from pathlib import Path

app = Flask(__name__)
DATA_DIR = Path("scan_data")

@app.route('/api/hosts')
def get_hosts():
    history_file = DATA_DIR / "port_history.json"
    if history_file.exists():
        with open(history_file) as f:
            history = json.load(f)
        
        hosts = []
        for ip, data in history.items():
            hosts.append({
                'ip': ip,
                'ports': len(data.get('ports', [])),
                'services': len(data.get('services', {}))
            })
        return jsonify(hosts)
    return jsonify([])

@app.route('/api/alerts')
def get_alerts():
    alerts_file = DATA_DIR / "alerts.json"
    if alerts_file.exists():
        with open(alerts_file) as f:
            alerts = json.load(f)
        return jsonify(sorted(alerts, key=lambda x: x['timestamp'], reverse=True))
    return jsonify([])

if __name__ == '__main__':
    app.run(debug=False, port=5000)
```

**Установка Flask:**

```bash
pip install flask flask-cors
```

---

## Troubleshooting

### Проблема: "Masscan not found"

**Решение:**

```bash
# Проверить установку
masscan --version

# Если не установлен - установить
# Linux
sudo apt-get install masscan

# macOS
brew install masscan

# Windows (WSL2)
wsl -d Ubuntu-22.04 bash -c "sudo apt-get install masscan"
```

### Проблема: "Permission denied" при запуске

**Решение:**

```bash
# Masscan требует прав администратора
sudo python3 port_scanner.py

# На Windows (в WSL)
wsl -d Ubuntu-22.04 bash -c "cd ~/port-scanner && sudo python3 port_scanner.py"
```

### Проблема: Email не отправляется

**Решение:**

1. **Проверить параметры Email:**
   ```bash
   python -c "import json; print(json.load(open('config.json'))['email'])"
   ```

2. **Убедиться что используется App Password (не реальный пароль):**
   - Gmail: https://myaccount.google.com/apppasswords
   - Outlook: https://account.live.com/password/reset

3. **Проверить SMTP параметры:**
   - Gmail: smtp.gmail.com:587
   - Outlook: smtp.office365.com:587
   - Яндекс: smtp.yandex.ru:465

4. **Проверить логи:**
   ```bash
   tail -f scanner.log | grep -i email
   ```

### Проблема: Telegram не работает

**Решение:**

1. **Проверить Bot Token:**
   ```bash
   python -c "import json; print(json.load(open('config.json'))['telegram'])"
   ```

2. **Проверить Chat ID:**
   - Правильный формат: только цифры
   - Для групп может начинаться с `-`

3. **Проверить интернет:**
   ```bash
   curl -I https://api.telegram.org
   ```

4. **Тест отправки:**
   ```bash
   python test_notifications.py
   ```

### Проблема: Сканирование очень медленное

**Решение:**

1. **Увеличить скорость в config.json:**
   ```json
   {
     "scanner": {
       "rate": "50000"  // Было 5000
     }
   }
   ```

2. **Сканировать только популярные порты:**
   ```json
   {
     "scanner": {
       "ports": "80,443,22,3306,5432"
     }
   }
   ```

3. **Сканировать меньший диапазон IP:**
   ```json
   {
     "scan_ranges": [
       "192.168.1.0/25"  // Вместо /24
     ]
   }
   ```

### Проблема: Ошибка JSON в config.json

**Решение:**

```bash
# Валидировать JSON
python -m json.tool config.json

# Если ошибка - открыть в редакторе
notepad config.json

# Проверить:
# - Запятые между элементами
# - Кавычки вокруг строк
# - Нет завершающей запятой в последнем элементе
```

### Проблема: "Port already in use"

**Решение:**

```bash
# Если запускаете веб-дашборд на порту 5000
# Изменить порт в app.py

# Или найти процесс использующий порт
# Linux/macOS
lsof -i :5000

# Windows
netstat -ano | findstr :5000
```

### Проблема: Недостаточно памяти

**Решение:**

1. **Сканировать меньший диапазон**
2. **Использовать более медленную скорость**
3. **Сканировать по частям:**
   ```json
   {
     "scan_ranges": [
       "192.168.1.0/26",  // Первая половина
       "192.168.1.64/26"  // Вторая половина
     ]
   }
   ```

### Проблема: Python модуль не найден

**Решение:**

```bash
# Активировать виртуальное окружение
source venv/bin/activate  # Linux/macOS
.\venv\Scripts\Activate.ps1  # Windows

# Переустановить зависимости
pip install -r requirements.txt

# Проверить установку
python -c "import requests; print('OK')"
```

---

## Безопасность

### Важные замечания

1. **Не коммитьте пароли в Git:**
   ```bash
   echo "config.json" >> .gitignore
   echo "scan_data/" >> .gitignore
   echo "scanner.log" >> .gitignore
   ```

2. **Ограничьте доступ к конфигурации:**
   ```bash
   chmod 600 config.json
   ```

3. **Используйте App Passwords:**
   - НЕ ваш реальный пароль аккаунта
   - Получить у провайдера Email

4. **Все соединения шифруются:**
   - Email: STARTTLS (587 port)
   - Telegram: HTTPS

---

## Поддержка

### Полезные ресурсы

- **Masscan:** https://github.com/robertdavidgraham/masscan
- **Python asyncio:** https://docs.python.org/3/library/asyncio.html
- **Telegram Bot API:** https://core.telegram.org/bots/api
- **Gmail SMTP:** https://support.google.com/mail/answer/7126229

### Проверка системы

```bash
# Все требования установлены?
python test_logic.py
python test_notifications.py

# Masscan работает?
masscan --version

# Конфиг правильный?
python -c "import json; json.load(open('config.json'))"

# Python синтаксис?
python -m py_compile port_scanner.py
```

---

## Заключение

✅ **Система полностью готова к использованию!**

**Следующие шаги:**

1. Отредактировать config.json
2. Установить Masscan
3. Запустить тесты
4. Развернуть на сервер
5. Настроить мониторинг

**Статус:** Production Ready 🚀

**Версия:** 1.0.0  
**Дата:** 3 мая 2026  
**Поддержка:** Все платформы (Linux, macOS, Windows)
