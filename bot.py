import discord
from discord.ext import commands
from discord import app_commands
import random
import asyncio
import json
import os
from datetime import datetime

# ─────────────────────────────────────────────
#  KONFIGURACE – uprav podle sebe
# ─────────────────────────────────────────────
TOKEN = "TVUJ_BOT_TOKEN_SEM"          # Discord bot token
TICKET_CATEGORY_ID = None             # ID kategorie pro tickety (int nebo None)
TICKET_LOG_CHANNEL_ID = None          # ID kanálu pro logy ticketů (int nebo None)
SUPPORT_ROLE_ID = None                # ID role support týmu (int nebo None)
# ─────────────────────────────────────────────

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ══════════════════════════════════════════════
#  FLAGY (uhádni vlajku)
# ══════════════════════════════════════════════
COUNTRIES = {
    "🇨🇿": "česká republika", "🇸🇰": "slovensko", "🇩🇪": "německo",
    "🇫🇷": "francie", "🇮🇹": "itálie", "🇪🇸": "španělsko",
    "🇵🇱": "polsko", "🇭🇺": "maďarsko", "🇦🇹": "rakousko",
    "🇧🇪": "belgie", "🇳🇱": "nizozemsko", "🇵🇹": "portugalsko",
    "🇸🇪": "švédsko", "🇳🇴": "norsko", "🇩🇰": "dánsko",
    "🇫🇮": "finsko", "🇨🇭": "švýcarsko", "🇬🇷": "řecko",
    "🇷🇴": "rumunsko", "🇧🇬": "bulharsko", "🇭🇷": "chorvatsko",
    "🇷🇸": "srbsko", "🇺🇦": "ukrajina", "🇷🇺": "rusko",
    "🇺🇸": "spojené státy", "🇬🇧": "velká británie", "🇨🇦": "kanada",
    "🇦🇺": "austrálie", "🇯🇵": "japonsko", "🇨🇳": "čína",
    "🇧🇷": "brazílie", "🇦🇷": "argentina", "🇲🇽": "mexiko",
    "🇮🇳": "indie", "🇰🇷": "jižní korea", "🇹🇷": "turecko",
    "🇪🇬": "egypt", "🇿🇦": "jihoafrická republika", "🇳🇬": "nigérie",
    "🇮🇱": "izrael", "🇸🇦": "saúdská arábie",
}

# Aktivní hry (user_id → stav)
active_games: dict[int, dict] = {}

# ══════════════════════════════════════════════
#  POMOCNÉ FUNKCE
# ══════════════════════════════════════════════

def game_embed(title, description, color=discord.Color.blurple()):
    embed = discord.Embed(title=title, description=description, color=color)
    embed.set_footer(text="🎮 Herní bot | napište odpověď do chatu")
    return embed

def end_game(user_id):
    active_games.pop(user_id, None)

# ══════════════════════════════════════════════
#  PŘÍKAZY – HRY
# ══════════════════════════════════════════════

@bot.command(name="vlajka", aliases=["flag"])
async def flag_game(ctx):
    """Uhádni, jaká země patří k vlajce."""
    if ctx.author.id in active_games:
        await ctx.send("⚠️ Už máš rozehranou hru! Ukonči ji příkazem `!stop`.")
        return

    flag, country = random.choice(list(COUNTRIES.items()))
    active_games[ctx.author.id] = {"type": "flag", "answer": country, "tries": 3}

    embed = game_embed(
        "🏳️ Uhádni vlajku!",
        f"## {flag}\nJaká země má tuto vlajku?\n\n"
        f"Máš **3 pokusy**. Piš česky, není citlivé na velikost písmen.",
        discord.Color.yellow()
    )
    await ctx.send(embed=embed)


@bot.command(name="cislo", aliases=["number"])
async def number_game(ctx, maxi: int = 100):
    """Bot si myslí číslo – hádej."""
    if ctx.author.id in active_games:
        await ctx.send("⚠️ Už máš rozehranou hru! Ukonči ji příkazem `!stop`.")
        return
    if maxi < 2:
        await ctx.send("Zadej číslo větší než 1.")
        return

    number = random.randint(1, maxi)
    active_games[ctx.author.id] = {"type": "number", "answer": number, "maxi": maxi, "tries": 0}

    embed = game_embed(
        "🔢 Uhádni číslo!",
        f"Myslím si číslo od **1** do **{maxi}**.\nZadávej čísla a já ti řeknu, zda je to víc nebo míň!",
        discord.Color.green()
    )
    await ctx.send(embed=embed)


@bot.command(name="mysli", aliases=["think"])
async def think_game(ctx, maxi: int = 100):
    """Ty si myslíš číslo – bot hádá."""
    if ctx.author.id in active_games:
        await ctx.send("⚠️ Už máš rozehranou hru! Ukonči ji příkazem `!stop`.")
        return
    if maxi < 2:
        await ctx.send("Zadej číslo větší než 1.")
        return

    low, high = 1, maxi
    guess = (low + high) // 2
    active_games[ctx.author.id] = {
        "type": "think", "low": low, "high": high,
        "guess": guess, "maxi": maxi, "tries": 1
    }

    embed = game_embed(
        "🧠 Myslím si číslo!",
        f"Mysli si číslo od **1** do **{maxi}**.\n\n"
        f"Je tvoje číslo **{guess}**?\n\n"
        "Odpověz:\n`ano` – uhodl jsem\n`vice` – tvoje číslo je větší\n`mene` – tvoje číslo je menší",
        discord.Color.purple()
    )
    await ctx.send(embed=embed)


@bot.command(name="kamen", aliases=["rps"])
async def rps_game(ctx):
    """Kámen, nůžky, papír."""
    embed = game_embed(
        "✊ Kámen, nůžky, papír!",
        "Napiš: `kámen`, `nůžky` nebo `papír`",
        discord.Color.orange()
    )
    active_games[ctx.author.id] = {"type": "rps"}
    await ctx.send(embed=embed)


@bot.command(name="kviz", aliases=["quiz"])
async def quiz_game(ctx):
    """Trivia kvíz – obecné vědomosti."""
    if ctx.author.id in active_games:
        await ctx.send("⚠️ Už máš rozehranou hru! Ukonči ji příkazem `!stop`.")
        return

    questions = [
        {"q": "Jaké je hlavní město Austrálie?", "a": "canberra",
         "options": "Sydney / Melbourne / Canberra / Brisbane"},
        {"q": "Kolik stran má dvanáctistěn?", "a": "12", "options": None},
        {"q": "Ve kterém roce přistáli lidé poprvé na Měsíci?", "a": "1969", "options": None},
        {"q": "Kdo napsal Hamlet?", "a": "shakespeare", "options": None},
        {"q": "Jaká je nejdelší řeka světa?", "a": "nil", "options": "Nil / Amazonka / Jangc'-ťiang"},
        {"q": "Kolik hráčů je ve fotbalovém týmu?", "a": "11", "options": None},
        {"q": "Z čeho se skládá voda (chemický vzorec)?", "a": "h2o", "options": None},
        {"q": "Kdo namaloval Mona Lisu?", "a": "leonardo da vinci",
         "options": None},
        {"q": "Jaká je nejmenší planeta sluneční soustavy?", "a": "merkur",
         "options": "Merkur / Mars / Pluto"},
        {"q": "Kolik je 17 × 13?", "a": "221", "options": None},
    ]

    q = random.choice(questions)
    active_games[ctx.author.id] = {"type": "quiz", "answer": q["a"], "tries": 2}

    desc = f"**{q['q']}**"
    if q["options"]:
        desc += f"\n\nMožnosti: {q['options']}"
    desc += "\n\nMáš **2 pokusy**."

    embed = game_embed("❓ Kvíz!", desc, discord.Color.blue())
    await ctx.send(embed=embed)


@bot.command(name="vyberpismeno", aliases=["letter"])
async def letter_game(ctx):
    """Hádej písmeno které myslím (A–Z)."""
    if ctx.author.id in active_games:
        await ctx.send("⚠️ Už máš rozehranou hru! Ukonči ji příkazem `!stop`.")
        return

    letter = random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    active_games[ctx.author.id] = {"type": "letter", "answer": letter.lower(), "tries": 5}

    embed = game_embed(
        "🔤 Uhádni písmeno!",
        "Myslím si písmeno A–Z. Máš **5 pokusů**!\nNapiš jedno písmeno.",
        discord.Color.teal()
    )
    await ctx.send(embed=embed)


@bot.command(name="stop")
async def stop_game(ctx):
    """Ukončí aktuální hru."""
    if ctx.author.id not in active_games:
        await ctx.send("Nemáš žádnou aktivní hru.")
        return
    g = active_games.pop(ctx.author.id)
    answer = g.get("answer", "?")
    await ctx.send(f"🛑 Hra ukončena. Správná odpověď byla: **{answer}**")


@bot.command(name="hry")
async def list_games(ctx):
    """Zobrazí seznam her."""
    embed = discord.Embed(title="🎮 Dostupné hry", color=discord.Color.gold())
    embed.add_field(name="!vlajka", value="Uhádni zemi podle vlajky (3 pokusy)", inline=False)
    embed.add_field(name="!cislo [max]", value="Bot si myslí číslo, ty hádáš (výchozí 1–100)", inline=False)
    embed.add_field(name="!mysli [max]", value="Ty si myslíš číslo, bot hádá binárně", inline=False)
    embed.add_field(name="!kamen", value="Kámen, nůžky, papír", inline=False)
    embed.add_field(name="!kviz", value="Trivia kvíz – obecné vědomosti (2 pokusy)", inline=False)
    embed.add_field(name="!vyberpismeno", value="Uhádni písmeno A–Z (5 pokusů)", inline=False)
    embed.add_field(name="!stop", value="Ukončí aktuální hru a ukáže odpověď", inline=False)
    await ctx.send(embed=embed)


# ══════════════════════════════════════════════
#  ZPRACOVÁNÍ ODPOVĚDÍ NA HRY
# ══════════════════════════════════════════════

@bot.listen("on_message")
async def handle_game_answers(message: discord.Message):
    if message.author.bot:
        return
    uid = message.author.id
    if uid not in active_games:
        return

    g = active_games[uid]
    content = message.content.strip().lower()

    # ── Vlajka ──────────────────────────────
    if g["type"] == "flag":
        if content == g["answer"]:
            end_game(uid)
            await message.add_reaction("✅")
            await message.reply(f"🎉 Správně! Je to **{g['answer'].title()}**!")
        else:
            g["tries"] -= 1
            if g["tries"] == 0:
                end_game(uid)
                await message.add_reaction("❌")
                await message.reply(f"😢 Bohužel, správná odpověď byla **{g['answer'].title()}**.")
            else:
                await message.reply(f"❌ Špatně! Zbývá ti {g['tries']} {'pokus' if g['tries'] == 1 else 'pokusy'}.")

    # ── Hádej číslo ─────────────────────────
    elif g["type"] == "number":
        if not content.lstrip("-").isdigit():
            return
        guess = int(content)
        g["tries"] += 1
        if guess == g["answer"]:
            end_game(uid)
            await message.reply(f"🎉 Přesně tak! Číslo bylo **{g['answer']}** – uhodl jsi za {g['tries']} pokusů!")
        elif guess < g["answer"]:
            await message.reply(f"📈 Víc! (pokus č. {g['tries']})")
        else:
            await message.reply(f"📉 Míň! (pokus č. {g['tries']})")

    # ── Bot hádá číslo ──────────────────────
    elif g["type"] == "think":
        low, high, guess = g["low"], g["high"], g["guess"]
        if content in ("ano", "jo", "yes", "správně", "spravne"):
            end_game(uid)
            await message.reply(f"🎉 Uhodl jsem **{guess}** za {g['tries']} pokusů!")
        elif content in ("vice", "více", "vetsi", "větší", "viac"):
            g["low"] = guess + 1
            if g["low"] > g["high"]:
                end_game(uid)
                await message.reply("🤔 Zdá se, že jsi mě oklamal. Hra ukončena.")
            else:
                g["guess"] = (g["low"] + g["high"]) // 2
                g["tries"] += 1
                await message.reply(
                    f"Je tvoje číslo **{g['guess']}**?\n`ano` / `vice` / `mene`"
                )
        elif content in ("mene", "méně", "mensi", "menší", "menej"):
            g["high"] = guess - 1
            if g["low"] > g["high"]:
                end_game(uid)
                await message.reply("🤔 Zdá se, že jsi mě oklamal. Hra ukončena.")
            else:
                g["guess"] = (g["low"] + g["high"]) // 2
                g["tries"] += 1
                await message.reply(
                    f"Je tvoje číslo **{g['guess']}**?\n`ano` / `vice` / `mene`"
                )

    # ── Kámen, nůžky, papír ─────────────────
    elif g["type"] == "rps":
        choices = {
            "kámen": "kamen", "kamen": "kamen",
            "nůžky": "nuzky", "nuzky": "nuzky", "nůžky": "nuzky",
            "papír": "papir", "papir": "papir",
        }
        bot_map = {"kamen": "Kámen ✊", "nuzky": "Nůžky ✌️", "papir": "Papír 🖐️"}
        wins = {("kamen", "nuzky"), ("nuzky", "papir"), ("papir", "kamen")}

        normalized = choices.get(content)
        if not normalized:
            return

        bot_choice = random.choice(["kamen", "nuzky", "papir"])
        end_game(uid)

        if normalized == bot_choice:
            result = "🤝 Remíza!"
        elif (normalized, bot_choice) in wins:
            result = "🎉 Vyhrál jsi!"
        else:
            result = "😈 Bot vyhrál!"

        await message.reply(
            f"Ty: **{bot_map[normalized]}**  vs  Bot: **{bot_map[bot_choice]}**\n{result}"
        )

    # ── Kvíz ────────────────────────────────
    elif g["type"] == "quiz":
        if content == g["answer"] or g["answer"] in content:
            end_game(uid)
            await message.add_reaction("✅")
            await message.reply(f"🎉 Správně! Odpověď je **{g['answer']}**!")
        else:
            g["tries"] -= 1
            if g["tries"] == 0:
                end_game(uid)
                await message.add_reaction("❌")
                await message.reply(f"😢 Bohužel, správná odpověď byla **{g['answer']}**.")
            else:
                await message.reply(f"❌ Špatně! Ještě {g['tries']} pokus.")

    # ── Hádej písmeno ───────────────────────
    elif g["type"] == "letter":
        if len(content) != 1 or not content.isalpha():
            return
        if content == g["answer"]:
            end_game(uid)
            await message.add_reaction("✅")
            await message.reply(f"🎉 Správně! Písmeno bylo **{g['answer'].upper()}**!")
        else:
            g["tries"] -= 1
            hint = "blíže" if abs(ord(content) - ord(g["answer"])) <= 3 else "daleko"
            if g["tries"] == 0:
                end_game(uid)
                await message.add_reaction("❌")
                await message.reply(f"😢 Konec pokusů. Písmeno bylo **{g['answer'].upper()}**.")
            else:
                await message.reply(
                    f"❌ Špatně (jsi {hint}). Zbývá {g['tries']} pokusů."
                )


# ══════════════════════════════════════════════
#  TICKET SYSTÉM
# ══════════════════════════════════════════════

class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="📩 Vytvořit ticket",
        style=discord.ButtonStyle.primary,
        custom_id="ticket_create"
    )
    async def create_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        user = interaction.user

        # Zkontroluj, zda uživatel nemá již otevřený ticket
        existing = discord.utils.get(guild.channels, name=f"ticket-{user.name.lower()}")
        if existing:
            await interaction.response.send_message(
                f"Už máš otevřený ticket: {existing.mention}", ephemeral=True
            )
            return

        # Nastav oprávnění kanálu
        category = guild.get_channel(TICKET_CATEGORY_ID) if TICKET_CATEGORY_ID else None
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
            guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True),
        }
        if SUPPORT_ROLE_ID:
            support_role = guild.get_role(SUPPORT_ROLE_ID)
            if support_role:
                overwrites[support_role] = discord.PermissionOverwrite(
                    view_channel=True, send_messages=True, read_message_history=True
                )

        channel = await guild.create_text_channel(
            name=f"ticket-{user.name}",
            category=category,
            overwrites=overwrites,
            topic=f"Ticket uživatele {user} | Otevřen: {datetime.utcnow().strftime('%Y-%m-%d %H:%M')} UTC"
        )

        embed = discord.Embed(
            title="🎫 Ticket otevřen",
            description=(
                f"Vítej {user.mention}! Napiš svůj problém a náš tým ti brzy odpoví.\n\n"
                "Kliknutím na tlačítko níže ticket **uzavřeš**."
            ),
            color=discord.Color.green(),
            timestamp=datetime.utcnow()
        )
        embed.set_footer(text=f"Ticket {user.name}")
        await channel.send(embed=embed, view=CloseTicketView())

        await interaction.response.send_message(
            f"✅ Tvůj ticket byl vytvořen: {channel.mention}", ephemeral=True
        )

        # Log
        if TICKET_LOG_CHANNEL_ID:
            log_ch = guild.get_channel(TICKET_LOG_CHANNEL_ID)
            if log_ch:
                log_embed = discord.Embed(
                    title="📋 Nový ticket",
                    description=f"Vytvořil: {user.mention}\nKanál: {channel.mention}",
                    color=discord.Color.blue(),
                    timestamp=datetime.utcnow()
                )
                await log_ch.send(embed=log_embed)


class CloseTicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="🔒 Zavřít ticket",
        style=discord.ButtonStyle.danger,
        custom_id="ticket_close"
    )
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        channel = interaction.channel
        guild = interaction.guild
        user = interaction.user

        embed = discord.Embed(
            title="🔒 Ticket se zavírá...",
            description=f"Ticket uzavřen uživatelem {user.mention}. Kanál bude smazán za 5 sekund.",
            color=discord.Color.red()
        )
        await interaction.response.send_message(embed=embed)

        # Log
        if TICKET_LOG_CHANNEL_ID:
            log_ch = guild.get_channel(TICKET_LOG_CHANNEL_ID)
            if log_ch:
                log_embed = discord.Embed(
                    title="📋 Ticket uzavřen",
                    description=f"Kanál: **#{channel.name}**\nUzavřel: {user.mention}",
                    color=discord.Color.orange(),
                    timestamp=datetime.utcnow()
                )
                await log_ch.send(embed=log_embed)

        await asyncio.sleep(5)
        await channel.delete(reason=f"Ticket uzavřen uživatelem {user}")


@bot.command(name="ticketpanel")
@commands.has_permissions(administrator=True)
async def ticket_panel(ctx):
    """Pošle panel pro vytváření ticketů (jen admin)."""
    embed = discord.Embed(
        title="🎫 Podpora / Tickety",
        description=(
            "Potřebuješ pomoc? Klikni na tlačítko níže a vytvoř si soukromý ticket.\n"
            "Náš tým ti odpoví co nejdříve!"
        ),
        color=discord.Color.blurple()
    )
    embed.set_footer(text="Ticket systém")
    await ctx.send(embed=embed, view=TicketView())
    await ctx.message.delete()


# ══════════════════════════════════════════════
#  STARTU BOTA
# ══════════════════════════════════════════════

@bot.event
async def on_ready():
    bot.add_view(TicketView())
    bot.add_view(CloseTicketView())
    print(f"✅ Bot přihlášen jako {bot.user} (ID: {bot.user.id})")
    await bot.change_presence(
        activity=discord.Activity(type=discord.ActivityType.playing, name="!hry | !ticketpanel")
    )


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ Nemáš oprávnění k tomuto příkazu.")
    elif isinstance(error, commands.CommandNotFound):
        pass  # Ignoruj neznámé příkazy
    else:
        await ctx.send(f"❌ Chyba: `{error}`")


bot.run(TOKEN)
