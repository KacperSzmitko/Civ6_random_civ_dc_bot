import logging
from settings import settings
import discord
from discord.ext import commands
import random
from collections import defaultdict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="civ!", intents=intents)


def random_civ(available_civs: list[str], nicks: list[str], civs_per_player: int = 1) -> dict[str, str]:
    assignments = defaultdict(list)
    for nick in nicks:
        for _ in range(civs_per_player):
            civ = random.choice(available_civs)
            assignments[nick].append(civ)
            available_civs.remove(civ)
    return assignments


def format_results(assignments: dict[str, list[str]]) -> str:
    return "\n".join([f"{nick}: {', '.join(civs)}" for nick, civs in assignments.items()])


def prepare_nicks(nicks: list[str]) -> list[str]:
    return [nick.strip().upper() for nick in nicks if nick.strip()]


@bot.command(name="los", help="Losuje civki dla podanych graczy. Syntax: civ!los <liczba_cywilizacji_per_gracz> <nick1> <nick2> ...")
async def civ_gen(ctx, civs_per_player: int, *nicks):
    if not nicks:
        await ctx.send("Podaj listę nicków!")
        return
    nicks = prepare_nicks(nicks)

    available_civs = settings.ALL_CIVS.copy()
    if len(nicks) > len(available_civs):
        await ctx.send("Za dużo graczy w stosunku do liczby cywilizacji!")
        return

    assignments = random_civ(available_civs, nicks, civs_per_player)
    result = format_results(assignments)
    await ctx.send(f"Wylosowano cywilizacje:\n{result}")


@bot.command(
    name="re",
    help="Ponownie losuje cywilizacje dla podanych nicków, unikając już przydzielonych",
)
async def reroll(ctx, *nicks):
    curr_state = ""
    if not nicks:
        await ctx.send("Podaj listę nicków!")
        return
    nicks = prepare_nicks(nicks)

    async for message in ctx.channel.history(limit=5):
        if message.author == bot.user and "Wylosowano cywilizacje" in message.content:
            curr_state = message.content
            break
    if not curr_state:
        await ctx.send("Najpierw użyj komendy civ!losuj, aby rozpocząć losowanie.")

    available_civs = settings.ALL_CIVS.copy()
    for line in curr_state.split("\n")[1:]:
        civ = line.split(": ")[1]
        player = line.split(": ")[0]
        if civ in available_civs and player not in nicks:
            available_civs.remove(civ)

    assignments = random_civ(available_civs, nicks)
    result = format_results(assignments)
    await ctx.send(f"Wylosowano cywilizacje:\n{result}")


@bot.event
async def on_ready():
    activity = discord.Activity(
        type=discord.ActivityType.watching,
        name="Type civ!helpme for commands"
    )
    await bot.change_presence(status=discord.Status.online, activity=activity)
    logger.info(f"{bot.user} is ready.")


if __name__ == "__main__":
    bot.run(settings.DISCORD_TOKEN)
