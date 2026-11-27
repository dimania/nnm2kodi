import asyncio
import aiohttp
from aiohttp_socks import ProxyConnector
from torrent_tracker_search.ClientBuilder import ClientBuilder
from torrent_tracker_search.source.nnmclub.NNMClubService import NNMClubService
from torrent_tracker_search.source.nnmclub.NNMClubClient import NNMClubClient

async def main():
    # 1. Создаем коннектор для SOCKS5 прокси
    # Замените URL на адрес вашего прокси (формат: socks5://[user:pass@]host:port)
    connector = ProxyConnector.from_url('socks5://127.0.0.1:10808')

    # 2. Создаем кастомную сессию aiohttp с этим коннектором
    custom_session = aiohttp.ClientSession(connector=connector)

    # 3. Инициализируем ClientBuilder и подменяем его сессию на нашу
    builder = ClientBuilder()
    builder.session = custom_session  # <- Ключевой момент

    # 4. Создаем клиент и сервис для NNM-Club
    (nnmclub_client,) = builder.build(clients=[NNMClubClient()])
    nnmclub_service = NNMClubService(nnmclub_client)

    try:
        # 5. Выполняем вход (метод синхронный, без await)
        nnmclub_service.login(session_id="b026c6a04e80ca9ede43b804cd92824d")

        # 6. Теперь все поисковые запросы пойдут через SOCKS5 прокси
        results = await nnmclub_service.search("Iron Man")
        print(f"Результаты поиска: {results}")

        if results:
            details = await nnmclub_service.torrent(results[0])
            print(f"Детали: {details}")

    finally:
        # 7. Закрываем нашу кастомную сессию
        await builder.session.close()

if __name__ == "__main__":
    asyncio.run(main())
    