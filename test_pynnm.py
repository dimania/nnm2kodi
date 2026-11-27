import requests
import pynnmclub
import logging

# Получаем тот самый логгер по имени
logger = logging.getLogger('pynnmclub')
logger.setLevel(logging.DEBUG)  # Устанавливаем минимальный уровень (DEBUG, INFO, WARNING, ERROR)

# Создаем обработчик для вывода в консоль
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.DEBUG)

# Задаем формат сообщений
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(formatter)

# Привязываем обработчик к логгеру
logger.addHandler(console_handler)

# Если выше настроен root-логгер и сообщения дублируются, раскомментируйте строку ниже:
# logger.propagate = False


# 1. Создаем собственную сессию requests
session = requests.Session()

# 2. Задаем настройки прокси (поддерживаются http, https, socks5)
session.proxies.update({
    'http': 'socks5h://127.0.0.1:10808',
    'https': 'socks5h://127.0.0.1:10808',
})

# 3. Передаем настроенную сессию в конструктор
nnmclub = pynnmclub.NNMClub(
    username='dimania',     # опционально
    password='dimania333',  # опционально
    session=session
)

results = nnmclub.search("Iron Man")

for torrent in results:
    print(torrent['topic'], torrent['seeders'], torrent['download_url'])
