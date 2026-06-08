#!/usr/bin/env python3
"""
Система мониторинга портов на базе Masscan
Многопоточное сканирование, анализ баннеров и уведомления о новых угрозах
"""

import json
import subprocess
import socket
import sys
import asyncio
import smtplib
import datetime
import logging
from pathlib import Path
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Set, Optional, Tuple
from enum import Enum
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import re


# ============ Конфигурация логирования ============
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scanner.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# ============ Типы данных и модели ============
class ServiceType(Enum):
    """Типы обнаруженных сервисов"""
    HTTP = "http"
    HTTPS = "https"
    SSH = "ssh"
    FTP = "ftp"
    SMTP = "smtp"
    DNS = "dns"
    UNKNOWN = "unknown"


@dataclass
class OpenPort:
    """Модель открытого порта"""
    ip: str
    port: int
    service: str = "unknown"
    banner: str = ""
    discovered_at: str = field(default_factory=lambda: datetime.datetime.now().isoformat())
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    def get_key(self) -> str:
        """Уникальный ключ для портов"""
        return f"{self.ip}:{self.port}"


@dataclass
class ThreatAlert:
    """Модель оповещения об угрозе"""
    threat_id: str
    ip: str
    port: int
    service: str
    alert_type: str  # "new_port", "service_changed"
    timestamp: str = field(default_factory=lambda: datetime.datetime.now().isoformat())
    description: str = ""


# ============ Управление данными ============
class DataManager:
    """Менеджер для работы с историческими данными"""
    
    def __init__(self, data_dir: str = "scan_data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.history_file = self.data_dir / "port_history.json"
        self.alerts_file = self.data_dir / "alerts.json"
        self._load_history()
    
    def _load_history(self):
        """Загружает историю из файла"""
        if self.history_file.exists():
            with open(self.history_file, 'r') as f:
                self.history = json.load(f)
        else:
            self.history = {}
    
    def _save_history(self):
        """Сохраняет историю в файл"""
        with open(self.history_file, 'w') as f:
            json.dump(self.history, f, indent=2)
    
    def get_previous_ports(self, ip: str) -> Set[int]:
        """Получает ранее обнаруженные порты для IP"""
        return set(self.history.get(ip, {}).get("ports", []))
    
    def add_ports(self, ports: List[OpenPort]) -> List[ThreatAlert]:
        """Добавляет новые порты и возвращает список новых угроз"""
        alerts = []
        
        for port in ports:
            if port.ip not in self.history:
                self.history[port.ip] = {
                    "ports": [],
                    "services": {},
                    "first_seen": datetime.datetime.now().isoformat()
                }
            
            if port.port not in self.history[port.ip]["ports"]:
                # Новый открытый порт - это угроза!
                alert = ThreatAlert(
                    threat_id=f"{port.ip}:{port.port}_{datetime.datetime.now().timestamp()}",
                    ip=port.ip,
                    port=port.port,
                    service=port.service,
                    alert_type="new_port",
                    description=f"Обнаружен новый открытый порт {port.port} на {port.ip}"
                )
                alerts.append(alert)
                self.history[port.ip]["ports"].append(port.port)
            
            # Обновляем информацию о сервисе
            self.history[port.ip]["services"][str(port.port)] = {
                "service": port.service,
                "banner": port.banner,
                "last_seen": port.discovered_at
            }
        
        self._save_history()
        return alerts
    
    def log_alert(self, alert: ThreatAlert):
        """Логирует оповещение об угрозе"""
        if self.alerts_file.exists():
            with open(self.alerts_file, 'r') as f:
                alerts = json.load(f)
        else:
            alerts = []
        
        alerts.append(asdict(alert))
        
        with open(self.alerts_file, 'w') as f:
            json.dump(alerts, f, indent=2)


# ============ Анализ баннеров ============
class BannerAnalyzer:
    """Анализатор баннеров для определения сервисов"""
    
    # Паттерны для определения сервисов
    PATTERNS = {
        ServiceType.HTTP: [r"HTTP/1\.[01]", r"Server:\s.*"],
        ServiceType.HTTPS: [r"SSL", r"TLS"],
        ServiceType.SSH: [r"SSH-2\.0", r"OpenSSH"],
        ServiceType.FTP: [r"220.*FTP", r"vsftpd"],
        ServiceType.SMTP: [r"220.*SMTP", r"ESMTP"],
        ServiceType.DNS: [r"DNS"],
    }
    
    @staticmethod
    def analyze(banner: str, port: int) -> Tuple[str, str]:
        """
        Анализирует баннер и определяет сервис
        Возвращает (service_name, confidence)
        """
        if not banner:
            return BannerAnalyzer._guess_by_port(port)
        
        for service_type, patterns in BannerAnalyzer.PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, banner, re.IGNORECASE):
                    return service_type.value, "high"
        
        return "unknown", "low"
    
    @staticmethod
    def _guess_by_port(port: int) -> Tuple[str, str]:
        """Угадывает сервис по номеру порта"""
        common_ports = {
            80: "http",
            443: "https",
            22: "ssh",
            21: "ftp",
            25: "smtp",
            53: "dns",
            3306: "mysql",
            5432: "postgresql",
            6379: "redis",
            27017: "mongodb",
        }
        service = common_ports.get(port, "unknown")
        return service, "medium"


# ============ Сканирование портов ============
class PortScanner:
    """Сканер портов с использованием Masscan"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.data_manager = DataManager()
        self.ports_to_scan = config.get("ports", "1-65535")
        self.rate = config.get("rate", "5000")
    
    def check_masscan_installed(self) -> bool:
        """Проверяет установку Masscan"""
        try:
            subprocess.run(["masscan", "--version"], capture_output=True, check=True)
            logger.info("Masscan найден")
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.error("Masscan не установлен. Установите: https://github.com/robertdavidgraham/masscan")
            return False
    
    async def scan_address(self, ip_range: str) -> List[OpenPort]:
        """Сканирует диапазон IP-адресов с помощью Masscan"""
        logger.info(f"Начинаю сканирование: {ip_range}")
        
        try:
            # Команда Masscan
            cmd = [
                "masscan",
                ip_range,
                "-p", self.ports_to_scan,
                "--rate", self.rate,
                "-oJ", "-"  # JSON output на stdout
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode != 0:
                logger.error(f"Masscan ошибка: {result.stderr}")
                return []
            
            ports = self._parse_masscan_output(result.stdout)
            logger.info(f"Найдено {len(ports)} открытых портов")
            
            return ports
        
        except subprocess.TimeoutExpired:
            logger.error("Timeout при сканировании")
            return []
        except Exception as e:
            logger.error(f"Ошибка при сканировании: {e}")
            return []
    
    def _parse_masscan_output(self, output: str) -> List[OpenPort]:
        """Парсит вывод Masscan в JSON формате"""
        ports = []
        
        try:
            # Masscan выдает массив JSON объектов
            lines = output.strip().split('\n')
            for line in lines:
                if line.strip():
                    try:
                        data = json.loads(line)
                        if isinstance(data, list):
                            for item in data:
                                port_obj = self._create_port_object(item)
                                if port_obj:
                                    ports.append(port_obj)
                        else:
                            port_obj = self._create_port_object(data)
                            if port_obj:
                                ports.append(port_obj)
                    except json.JSONDecodeError:
                        continue
        except Exception as e:
            logger.error(f"Ошибка при парсинге Masscan: {e}")
        
        return ports
    
    def _create_port_object(self, item: Dict) -> Optional[OpenPort]:
        """Создает объект OpenPort из JSON"""
        try:
            ip = item.get("ip")
            port = item.get("ports", [{}])[0].get("port")
            
            if ip and port:
                service, _ = BannerAnalyzer.analyze("", port)
                return OpenPort(
                    ip=ip,
                    port=port,
                    service=service
                )
        except Exception as e:
            logger.error(f"Ошибка при создании OpenPort: {e}")
        
        return None
    
    async def banner_grab(self, port_obj: OpenPort, timeout: int = 5) -> str:
        """Получает баннер от сервиса"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            sock.connect((port_obj.ip, port_obj.port))
            
            banner = sock.recv(1024).decode(errors='ignore')
            sock.close()
            
            return banner
        except Exception as e:
            logger.debug(f"Ошибка при grabbing баннера {port_obj.ip}:{port_obj.port}: {e}")
            return ""
    
    async def analyze_ports(self, ports: List[OpenPort]) -> List[OpenPort]:
        """Анализирует найденные порты и получает баннеры"""
        tasks = []
        
        for port in ports:
            task = self._analyze_single_port(port)
            tasks.append(task)
        
        analyzed_ports = await asyncio.gather(*tasks)
        return [p for p in analyzed_ports if p]
    
    async def _analyze_single_port(self, port: OpenPort) -> OpenPort:
        """Анализирует отдельный порт"""
        banner = await self.banner_grab(port)
        service, _ = BannerAnalyzer.analyze(banner, port.port)
        
        port.banner = banner[:100] if banner else ""
        port.service = service
        
        return port


# ============ Отправка уведомлений ============
class NotificationManager:
    """Менеджер для отправки уведомлений"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.email_config = config.get("email", {})
        self.telegram_config = config.get("telegram", {})
    
    async def send_alert(self, alert: ThreatAlert):
        """Отправляет оповещение всеми доступными каналами"""
        if self.email_config.get("enabled"):
            await self._send_email(alert)
        
        if self.telegram_config.get("enabled"):
            await self._send_telegram(alert)
    
    async def _send_email(self, alert: ThreatAlert):
        """Отправляет оповещение по Email"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_config.get('from')
            msg['To'] = self.email_config.get('to')
            msg['Subject'] = f"[ALERT] Новая угроза: {alert.ip}:{alert.port}"
            
            body = f"""
Обнаружена новая угроза!

IP адрес: {alert.ip}
Порт: {alert.port}
Сервис: {alert.service}
Тип угрозы: {alert.alert_type}
Время: {alert.timestamp}

Описание:
{alert.description}

Действия:
1. Проверьте сервис на открытом порте
2. Убедитесь в легальности запущенного сервиса
3. Примите необходимые меры безопасности
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(
                self.email_config.get('smtp_server'),
                self.email_config.get('smtp_port', 587)
            )
            server.starttls()
            server.login(
                self.email_config.get('username'),
                self.email_config.get('password')
            )
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Email отправлена на {self.email_config.get('to')}")
        
        except Exception as e:
            logger.error(f"Ошибка при отправке Email: {e}")
    
    async def _send_telegram(self, alert: ThreatAlert):
        """Отправляет оповещение в Telegram"""
        try:
            import requests
            
            bot_token = self.telegram_config.get('bot_token')
            chat_id = self.telegram_config.get('chat_id')
            
            message = f"""
🚨 ОПОВЕЩЕНИЕ О НОВОЙ УГРОЗЕ

IP: {alert.ip}
Порт: {alert.port}
Сервис: {alert.service}
Тип: {alert.alert_type}
Время: {alert.timestamp}

{alert.description}
            """
            
            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            data = {
                'chat_id': chat_id,
                'text': message
            }
            
            response = requests.post(url, data=data)
            
            if response.status_code == 200:
                logger.info(f"Telegram оповещение отправлено")
            else:
                logger.error(f"Ошибка Telegram API: {response.text}")
        
        except Exception as e:
            logger.error(f"Ошибка при отправке Telegram: {e}")


# ============ Главное приложение ============
class PortMonitoringSystem:
    """Основная система мониторинга портов"""
    
    def __init__(self, config_file: str = "config.json"):
        with open(config_file, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        self.scanner = PortScanner(self.config.get("scanner", {}))
        self.notifier = NotificationManager(self.config)
        self.data_manager = self.scanner.data_manager
    
    async def run_scan(self):
        """Запускает цикл сканирования"""
        if not self.scanner.check_masscan_installed():
            return
        
        for ip_range in self.config.get("scan_ranges", []):
            logger.info(f"Сканирование диапазона: {ip_range}")
            
            # Сканируем порты
            ports = await self.scanner.scan_address(ip_range)
            
            if not ports:
                logger.warning(f"Открытых портов не найдено в {ip_range}")
                continue
            
            # Анализируем порты
            analyzed_ports = await self.scanner.analyze_ports(ports)
            
            # Сохраняем и получаем новые угрозы
            alerts = self.data_manager.add_ports(analyzed_ports)
            
            # Отправляем оповещения
            for alert in alerts:
                self.data_manager.log_alert(alert)
                await self.notifier.send_alert(alert)
                logger.warning(f"ALERT: {alert.description}")
        
        logger.info("Сканирование завершено")
    
    async def run_scheduled(self, interval_minutes: int = 60):
        """Запускает периодическое сканирование"""
        logger.info(f"Запуск периодического сканирования каждые {interval_minutes} минут")
        
        while True:
            await self.run_scan()
            await asyncio.sleep(interval_minutes * 60)


# ============ Точка входа ============
async def main():
    """Главная функция"""
    try:
        system = PortMonitoringSystem("config.json")
        await system.run_scan()
    except FileNotFoundError:
        logger.error("config.json не найден. Создайте конфигурационный файл.")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
