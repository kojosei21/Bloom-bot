import discord
from discord.ext import commands
import os
import dotenv

dotenv.load_dotenv()


TOKEN = os.getenv("TOKEN")
INTENTS = discord.Intents.all()
COMMAND_PREFIX = "!"

client = commands.Bot(command_prefix=COMMAND_PREFIX,
                      intents=INTENTS)


@client.command(name="deleteC")
async def sync_test(ctx):
    GUILD = discord.Object(id=int(os.getenv("GUILD_SERVER")))

    client.tree.clear_commands(guild=GUILD)
    client.tree.copy_global_to(guild=GUILD)
    synced = await client.tree.sync(guild=GUILD)

    await ctx.send(f"{len(synced)} commandes Supprimées !")


@client.command(name="sync")
async def sync(ctx):
    GUILD = discord.Object(id=int(os.getenv("GUILD_SERVER")))

    client.tree.copy_global_to(guild=GUILD)
    synced = await client.tree.sync(guild=GUILD)

    await ctx.send(f"{len(synced)} commandes synchronisées !")

