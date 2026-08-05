import discord
import aiosqlite
from database import data
from discord import app_commands
from discord.ext import commands
from database import data

class Data_user(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="stats", description="Regarde tes Statistiques")
    async def stats(self, interaction : discord.Interaction):
        await interaction.response.defer()

        try:
            user_id = interaction.user.id
            exp = await data.get_exp(user_id=user_id)
            level = await data.get_level(user_id=user_id)

            embed = discord.Embed(
                color=discord.Color.pink(),
                title="Vos Statistiques"
            )
            embed.add_field(name="Ton Niveau", value=f"Level : {level}")
            embed.add_field(name="Ton Experience", value=f"Exp : {exp}")
            embed.set_author(name=interaction.user.display_name)
            embed.set_thumbnail(url=interaction.user.display_avatar.url)
            embed.set_footer(text="Bot Fait par kojosei12")

            await interaction.followup.send(embed=embed)

        except Exception as e:
            print(f"❌ Error in stats command: {e}")
            await interaction.followup.send(f"❌ Une erreur est survenue: `{e}`")


    @app_commands.command(name="registerall", description="Register all members in database")
    @app_commands.checks.has_permissions(administrator=True)
    async def registerall(self, interaction: discord.Interaction):
        await interaction.response.defer()

        async with aiosqlite.connect("database/Blossom.db") as conn:

            count = 0
            for member in interaction.guild.members:
                if not member.bot:
                    await conn.execute(
                        """INSERT INTO members (id, name, exp, expgain, expmult, level, levelcap) 
                        VALUES (?, ?, 0, 1, 1, 0, 50)""",
                        (member.id, member.name)
                    )
                    count += 1

            await conn.commit()
            await conn.close()

            await interaction.followup.send(f"✅ Registered **{count}** members in database!")


    @app_commands.command(name="ping", description="Check bot latency")
    async def ping(self, interaction: discord.Interaction):
        await interaction.response.send_message(
            f"🏓 Pong! Latency: {round(self.bot.latency * 1000)}ms"
        )

async def setup(bot):
    await bot.add_cog(Data_user(bot))