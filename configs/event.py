from configs import config
from database import data
import os


@config.client.event
async def on_resumed():
    print("🔄 Bot reconnecté !")


@config.client.event
async def on_member_ban(member):
    await data.delete_leaved_member(member)
    await data.banned_member(member)


@config.client.event
async def on_message(message):

    if message.author == config.client.user:
        return
    
    await config.client.process_commands(message)
    await data.rewards_and_check(message.author)


@config.client.event
async def on_member_join(member):
    data.register_new_member(member)
    member.add_roles(int(os.getenv("ID_ROLE_BLOSSOM")))


@config.client.event
async def on_member_remove(member):
    data.delete_leaved_member(member)

