import discord
import aiosqlite
import os
from configs import config



async def get_bans(guild):
    async with aiosqlite.connect("database/Blossom.db") as conn:
        count = 0

        async for ban in guild.bans():
            await conn.execute(
                "INSERT OR IGNORE INTO banned (id, name) VALUES (?, ?)",
                (ban.user.id, ban.user.name)
            )
            count += 1

        await conn.commit()

        print(f"✅ Registered {count} members Banned in database!")

async def get_member(guild):
    async with aiosqlite.connect("database/Blossom.db") as conn:
        count = 0
        for member in guild.members:
            if not member.bot:
                await conn.execute(
                    """INSERT OR IGNORE INTO members (id, name, exp, expgain, expmult, level, levelcap) 
                    VALUES (?, ?, 0, 1, 1, 0, 50)""",
                    (member.id, member.name)
                )
                count += 1

            await conn.commit()

        print(f"✅ Registered {count} members in database!")

async def get_roles(guild):
    async with aiosqlite.connect("database/Blossom.db") as conn:
        count = 0

        for role in guild.roles:
            await conn.execute(
                "INSERT OR IGNORE INTO roles (id, name) VALUES (?, ?)",
                (role.id, role.name)
            )
            count += 1

        await conn.commit()

        print(f"✅ Registered {count} Roles in database!")


async def setup_db(guild):
    async with aiosqlite.connect("database/Blossom.db") as conn:

        await conn.execute("""
            CREATE TABLE IF NOT EXISTS members (
                id INTEGER NOT NULL,
                name TEXT NOT NULL,
                exp INTEGER NOT NULL,
                expgain INTEGER NOT NULL,
                expmult INTEGER NOT NULL,
                level INTEGER NOT NULL,
                levelcap INTEGER NOT NULL
            )
        """)

        await conn.execute("""
            CREATE TABLE IF NOT EXISTS banned (
                id INTEGER NOT NULL,
                name TEXT NOT NULL
            )
        """)

        await conn.execute("""
            CREATE TABLE IF NOT EXISTS roles (
                id INTEGER NOT NULL,
                name TEXT NOT NULL
            )
        """)

    await get_member(guild)
    await get_bans(guild)
    await get_roles(guild)

    print("database initialisé !")



async def get_name(user_id):
    """Get user name from database"""
    async with aiosqlite.connect("database/Blossom.db") as conn:
        await conn.execute(
            "SELECT name FROM members WHERE id = ?",
            (user_id,)
        )
        result = conn.fetchone()

        if result:
            return result[0]

async def get_exp(user_id):
    """Get user exp from database"""
    async with aiosqlite.connect("database/Blossom.db") as conn:
        await conn.execute(
            "SELECT exp FROM members WHERE id = ?",
            (user_id,)
        )
        result = conn.fetchone()

        if result:
            return result[0]

async def get_expgain(user_id):
    async with aiosqlite.connect("database/Blossom.db") as conn:
        await conn.execute(
            "SELECT expgain FROM members WHERE id = ?",
            (user_id,)
        )
        result = conn.fetchone()
        
        if result:
            return result[0]

async def get_expmult(user_id):
    async with aiosqlite.connect("database/Blossom.db") as conn:
        await conn.execute(
            "SELECT expmult FROM members WHERE id = ?",
            (user_id,)
        )
        result = conn.fetchone()
        
        if result:
            return result[0]

async def get_level(user_id):
    """Get user level from database"""
    async with aiosqlite.connect("database/Blossom.db") as conn:
        await conn.execute(
            "SELECT level FROM members WHERE id = ?",
            (user_id,)
        )
        result = conn.fetchone()

        if result:
            return result[0]

async def get_levelcap(user_id):
    """Get user level from database"""
    async with aiosqlite.connect("database/Blossom.db") as conn:
        await conn.execute(
            "SELECT levelcap FROM members WHERE id = ?",
            (user_id,)
        )
        result = conn.fetchone()
    
        if result:
            return result[0]



async def register_new_member(member):
    async with aiosqlite.connect("database/Blossom.db") as conn:
        await conn.execute(f"INSERT INTO members (id, name, exp, expgain, expmult, level, levelcap) VALUES (?, ?, 0, 1, 1, 0, 50)",
                    (member.id, member.name))
        await conn.commit()

async def delete_member(member):
    async with aiosqlite.connect("database/Blossom.db") as conn:
        await conn.execute("DELETE FROM members WHERE id = ?",
                        (member.id,))
        await conn.commit()

async def banned_member(member):
    async with aiosqlite.connect("database/Blossom.db") as conn:
            await conn.execute("INSERT INTO banned (id, name) VALUES (?, ?)",
                            (member.id, member.name))
            await conn.commit()



async def rewards_and_check(member):
    async with aiosqlite.connect("database/Blossom.db") as conn:
        # Get expgain and expmult
        cursor = await conn.execute(
            "SELECT expgain, expmult, exp, level, levelcap FROM members WHERE id = ?",
            (member.id,)
        )
        row = await cursor.fetchone()

        if not row:
            return

        expgain, expmult, exp, level, levelcap = row
        xp_reward = expgain * expmult
        new_exp = exp + xp_reward

        # Update XP
        await conn.execute(
            "UPDATE members SET exp = ? WHERE id = ?",
            (new_exp, member.id)
        )

        # Check level up
        if new_exp >= levelcap:
            new_levelcap = int(levelcap * 1.1)
            await conn.execute(
                "UPDATE members SET level = level + 1, exp = ?, levelcap = ? WHERE id = ?",
                (new_exp - levelcap, new_levelcap, member.id)
            )
            await conn.commit()
            await levelup_embed(member)
        else:
            await conn.commit()

async def levelup_embed(member):
    niveau = get_level(member.id)
    channel = await config.client.fetch_channel(int(os.getenv("ID_SALON_NIVEAU_TEST")))
    
    embed = discord.Embed(title="Nouveau niveau !" ,
                          color=discord.Color.pink())
    embed.add_field(name="Passage de niveau", 
                                value=f"{member.name} Tu est passer Niveau {niveau + 1} !")
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.set_footer(text="Bot Fait par kojosei12")

    await channel.send(embed=embed)

async def rewards_messages(member):
    xpgain = get_expgain(member.id)
    xpmult = get_expmult(member.id)
    xprewards = xpgain * xpmult

    async with aiosqlite.connect("database/Blossom.db") as conn:
        await conn.execute(f"UPDATE members SET exp = exp + ? WHERE id = ?",
                    (xprewards ,member.id))
        await conn.commit()

