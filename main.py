import os
import discord
from database import data
from configs import config
from configs import event


@config.client.event
async def on_ready():
    GUILD = config.client.get_guild(int(os.getenv("GUILD_SERVER_TEST")))
    humans = len([m for m in GUILD.members if not m.bot])

    await data.setup_db(guild=GUILD)

    cogs = ["Cog.data_user"]
    try:
        for cog in cogs:
            await config.client.load_extension(cog)
            print(f"✅ Cog : {cog} Chargé avec succès")
    except Exception as e:
        print(f"❌ Erreur de chargement : {e}")

    print("="*40)
    print(f" 📰 - Serveur name : {GUILD.name}")
    print(f" 🆔 - Client id : {config.client.user.id}")
    print(f" 🪪 - Client Name : {config.client.user.name}")
    print(f" 🙋 - Number Members : {humans}")
    print("="*40)


config.client.run(config.TOKEN)
