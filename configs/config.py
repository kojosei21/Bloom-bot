from configs import config
from database import data
import discord
import os


@config.client.event
async def on_resumed():
    print("🔄 Bot reconnecté !")


@config.client.event
async def on_member_ban(guild ,user):
    await data.delete_member(user)
    await data.banned_member(user)


@config.client.event
async def on_message(message):

    if message.author == config.client.user:
        return
    
    await config.client.process_commands(message)
    await data.rewards_and_check(message.author)


@config.client.event
async def on_member_join(member):
    role = discord.Object(id=int(os.getenv("ID_ROLE_BLOSSOM_TEST")))
    await data.register_new_member(member)
    await member.add_roles(role)


@config.client.event
async def on_member_remove(member):
    await data.delete_member(member)
