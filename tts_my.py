import asyncio
import aiohttp
from aiohttp_socks import ProxyConnector
from torrent_tracker_search.ClientBuilder import ClientBuilder
from torrent_tracker_search.source.nnmclub.NNMClubClient import NNMClubClient
from torrent_tracker_search.source.nnmclub.NNMClubService import NNMClubService
from torrent_tracker_search.source.nnmclub.NNMClubURL import NNMClubURL


async def main():
    tracked = []  # все уникальные сессии, которые нужно закрыть

    def track(s):
        if s is not None and all(id(s) != id(x) for x in tracked):
            tracked.append(s)
            print(f"tracked session: {hex(id(s))}")

    # 1. Наша сессия с SOCKS5
    connector = ProxyConnector.from_url("socks5://127.0.0.1:10808")
    custom_session = aiohttp.ClientSession(connector=connector)
    track(custom_session)

    # 2. Билдер создаёт свою сессию в __init__ — фиксируем её, чтобы не потерять
    builder = ClientBuilder()
    track(builder.session)

    # 3. Подменяем сессию билдера на нашу (с прокси)
    builder.session = custom_session

    # 4. Клиент может создать свою сессию в __init__ — тоже фиксируем
    client = NNMClubClient()
    track(getattr(client, "session", None))

    (nnmclub_client,) = builder.build(clients=[client])
    track(builder.session)
    track(nnmclub_client.session)

    # 5. Проверяем, что запросы реально пойдут через прокси
    assert nnmclub_client.session is custom_session, (
        "Клиент НЕ использует нашу SOCKS5-сессию — "
        "прокси работать не будет!"
    )

    nnmclub_service = NNMClubService(nnmclub_client)
    nnmclub_service.login(session_id="b026c6a04e80ca9ede43b804cd92824d")
    
    #topic_id = 1897574
    #topic_url = f"https://nnmclub.to/forum/viewtopic.php?t={topic_id}"
    #
    #async with session.get(
    #    topic_url,
    #    ssl=False,
    #    allow_redirects=True
    #) as response:
    #    if response.status == 200:
    #        html = await response.text(encoding="windows-1251")
    #        print(f"Получено {len(html)} символов HTML")
    #    else:
    #        print(f"HTTP {response.status}")
    #

    
    try:
        async with nnmclub_client.session.get(
            NNMClubURL.VIEW_TOPIC.url,
            params={"t": 1897574},
            ssl=False,            
            allow_redirects=True,
        ) as response:
            if response.status == 200:
                html = await response.text(encoding="windows-1251")
                print(f"Получено {len(html)} символов HTML")
                print(f"{html}")
            else:
                print(f"HTTP {response.status}")
    finally:
        for s in tracked:
            try:
                await s.close()
                print(f"closed {hex(id(s))}")
            except Exception as e:
                print(f"close error {hex(id(s))}: {e}")


asyncio.run(main())