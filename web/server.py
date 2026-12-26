import logging
from aiohttp import web
from config import PORT
from web.dl import download_handler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def _alive(request):
    return web.Response(text="Bot is running")


async def web_server(bot_client):
    app = web.Application(client_max_size=30 * 1024 * 1024)
    app["bot_client"] = bot_client

    app.router.add_get("/", _alive)
    # Browser download directly from the original Telegram file in BIN_CHANNEL.
    app.router.add_route("*", "/dl/{file_id}", download_handler)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", int(PORT))
    await site.start()
    logger.info(f"✅ Web server started on port {PORT}")
    return runner
