# bot.py
"""Igor — weird Discord personality bot for RadioSpiral's Outer Limits."""

import logging
import os
from pathlib import Path

import discord
from dotenv import load_dotenv

logger = logging.getLogger("igor")

from handlers import MatchResult, dispatch, mentions_name, resolve_bot_name
from responses import load_pool, pick_response

load_dotenv()

BOT_NAME = resolve_bot_name(os.getenv("BOT_NAME"))

DATA_DIR = Path(__file__).parent / "data"

# Load all response pools at startup; empty pools fall back to snark
POOLS = {
    MatchResult.GREETING: load_pool(DATA_DIR / "greetings.txt"),
    MatchResult.GOODNIGHT: load_pool(DATA_DIR / "goodnight.txt"),
    MatchResult.THANKS: load_pool(DATA_DIR / "thanks.txt"),
    MatchResult.SNARK: load_pool(DATA_DIR / "snark.txt"),
}

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)


@client.event
async def on_ready():
    logger.info(f"Igor is lurking as {client.user}")


@client.event
async def on_message(message: discord.Message):
    # Never respond to ourselves
    if message.author == client.user:
        return

    text = message.content
    is_mentioned = (
        client.user in message.mentions
        or isinstance(message.channel, discord.DMChannel)
        or mentions_name(text, BOT_NAME)
    )

    logger.debug(f"MSG [{message.channel}] {message.author}: {text!r} (mentioned={is_mentioned})")

    result = dispatch(text, is_mentioned)
    if result is None:
        return

    response = pick_response(POOLS[result], POOLS[MatchResult.SNARK])
    logger.info(f"RESPOND [{result.name}]: {response!r}")
    if response:
        await message.channel.send(response)


def main():
    token = os.getenv("DISCORD_BOT_TOKEN")
    if not token:
        print("Error: DISCORD_BOT_TOKEN not set in .env")
        raise SystemExit(1)
    logging.basicConfig(level=logging.DEBUG, format="%(asctime)s %(levelname)-8s %(name)s %(message)s")
    client.run(token)


if __name__ == "__main__":
    main()
