"""
main.py — Discord bot core
Run: python main.py
"""

from __future__ import annotations

import asyncio
import json
import logging
import random
import re
import time
from pathlib import Path
from typing import Optional

import discord
from discord import app_commands
from discord.ext import tasks

import config
from database import Database
from matcher import TriggerMatcher

# ─── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.DEBUG if config.DEBUG_MODE else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("bot")

# ─── Ensure datasets exist ────────────────────────────────────────────────────
def _ensure_datasets() -> None:
    if not Path("triggers.json").exists() or not Path("responses.json").exists():
        log.info("Dataset files missing — running generator …")
        import generator
        generator.main()


_ensure_datasets()

# ─── Load response pool ───────────────────────────────────────────────────────
with open("responses.json", encoding="utf-8") as _f:
    RESPONSES: dict[str, list[str]] = json.load(_f)

# ─── Discord setup ────────────────────────────────────────────────────────────
intents = discord.Intents.default()
intents.message_content = True
intents.members = True


class AutoChatBot(discord.Client):
    def __init__(self) -> None:
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)
        self.db = Database()
        self.matcher = TriggerMatcher()
        # Track channels being actively watched for dead-chat
        self._watched_channels: set[int] = set()
        # Per-channel recent responses (in-memory fast cache)
        self._recent: dict[int, list[str]] = {}

    async def setup_hook(self) -> None:
        await self.tree.sync()
        self.dead_chat_revival.start()
        log.info("Bot is set up and slash commands synced.")

    async def on_ready(self) -> None:
        log.info(f"Logged in as {self.user} (ID: {self.user.id})")
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name="the server 👀",
            )
        )

    # ─── Welcome / Goodbye ────────────────────────────────────────────────────

    async def on_member_join(self, member: discord.Member) -> None:
        channel = (
            member.guild.system_channel
            or next(
                (c for c in member.guild.text_channels if c.permissions_for(member.guild.me).send_messages),
                None,
            )
        )
        if not channel:
            return

        welcome_pool = RESPONSES.get("welcome", [])
        if not welcome_pool:
            return

        response = random.choice(welcome_pool)
        # Personalise with actual username
        response = response.replace("{user}", member.mention).replace("bro", member.mention, 1)

        embed = discord.Embed(
            description=response,
            color=discord.Color.green(),
        )
        embed.set_author(name=f"Welcome, {member.display_name}!", icon_url=member.display_avatar.url)
        await channel.send(embed=embed)
        log.debug(f"Welcomed {member} in {member.guild.name}")

    async def on_member_remove(self, member: discord.Member) -> None:
        channel = member.guild.system_channel or next(
            (c for c in member.guild.text_channels if c.permissions_for(member.guild.me).send_messages),
            None,
        )
        if not channel:
            return

        goodbye_lines = [
            f"**{member.display_name}** has left the server. We'll miss you! 👋",
            f"**{member.display_name}** dipped. Take care out there 🌊",
            f"Farewell **{member.display_name}**! Hope to see you again 🌙",
            f"**{member.display_name}** logged off for the last time. GN 💤",
            f"We lost one — **{member.display_name}** has left the building ✌️",
            f"**{member.display_name}** peaced out. Respect 🫡",
        ]
        await channel.send(random.choice(goodbye_lines))

    # ─── Main message handler ─────────────────────────────────────────────────

    async def on_message(self, message: discord.Message) -> None:
        # Ignore bots (including self)
        if message.author.bot:
            return
        # Ignore DMs
        if not message.guild:
            return
        # Skip very short noise (single chars)
        if len(message.content.strip()) < 2:
            return

        # Update channel activity timestamp
        self.db.update_channel_activity(message.channel.id)
        self._watched_channels.add(message.channel.id)

        # Channel whitelist / blacklist check
        if not self.db.is_channel_allowed(message.guild.id, message.channel.id):
            return

        # Cooldown check
        if self.db.is_on_cooldown(message.author.id, message.channel.id):
            return

        # Match trigger category
        category = self.matcher.match(message.content)
        if not category:
            # 8 % chance to respond generically to any message
            if random.random() > 0.08:
                return
            category = "general"

        # Pick a fresh response (avoid recent repeats)
        response = self._pick_response(message.channel.id, category)
        if not response:
            return

        # Personalise {user} placeholder
        response = response.replace("{user}", message.author.mention)

        # Apply cooldown before sending (prevents race conditions)
        self.db.set_cooldown(message.author.id, message.channel.id)
        self.db.record_response(message.channel.id, response)
        self._track_recent(message.channel.id, response)

        # Log to DB
        self.db.log_interaction(
            guild_id=message.guild.id,
            channel_id=message.channel.id,
            user_id=message.author.id,
            category=category,
            message=message.content[:500],
            response=response,
        )

        # Simulate typing for a natural feel
        async with message.channel.typing():
            delay = random.uniform(0.6, 1.8)
            await asyncio.sleep(delay)

        await message.channel.send(response)

        # Optional emoji reaction
        if random.random() < config.REACTION_CHANCE:
            await self._add_reaction(message)

        if config.DEBUG_MODE:
            log.debug(f"[{category}] {message.author}: {message.content[:80]} → {response[:60]}")

    # ─── Dead-chat revival ────────────────────────────────────────────────────

    @tasks.loop(seconds=60)
    async def dead_chat_revival(self) -> None:
        for channel_id in list(self._watched_channels):
            silence = self.db.seconds_since_last_message(channel_id)
            if silence >= config.DEAD_CHAT_INTERVAL:
                channel = self.get_channel(channel_id)
                if not channel:
                    continue
                if not isinstance(channel, discord.TextChannel):
                    continue
                pool = RESPONSES.get("dead_chat", [])
                if pool:
                    msg = random.choice(pool)
                    try:
                        await channel.send(msg)
                        self.db.update_channel_activity(channel_id)
                        log.info(f"Dead-chat revival in #{channel.name}")
                    except discord.Forbidden:
                        pass

    @dead_chat_revival.before_loop
    async def before_revival(self) -> None:
        await self.wait_until_ready()

    # ─── Helpers ──────────────────────────────────────────────────────────────

    def _track_recent(self, channel_id: int, response: str) -> None:
        if channel_id not in self._recent:
            self._recent[channel_id] = []
        self._recent[channel_id].append(response)
        if len(self._recent[channel_id]) > config.MAX_RESPONSE_HISTORY:
            self._recent[channel_id].pop(0)

    def _pick_response(self, channel_id: int, category: str) -> Optional[str]:
        pool = RESPONSES.get(category, RESPONSES.get("general", []))
        if not pool:
            return None

        recent = set(self._recent.get(channel_id, []))
        fresh = [r for r in pool if r not in recent]

        if not fresh:
            # All options used recently — reset and pick from full pool
            self._recent[channel_id] = []
            fresh = pool

        return random.choice(fresh)

    async def _add_reaction(self, message: discord.Message) -> None:
        emojis = ["🔥", "💯", "😂", "👌", "✅", "💪", "🙌", "😎", "🤙", "⚡", "🎯", "👑"]
        try:
            await message.add_reaction(random.choice(emojis))
        except (discord.Forbidden, discord.HTTPException):
            pass


# ─── Slash commands ───────────────────────────────────────────────────────────
bot = AutoChatBot()


@bot.tree.command(name="info", description="Show server and bot information")
async def cmd_info(interaction: discord.Interaction) -> None:
    embed = discord.Embed(
        title="📋 Server Info",
        color=discord.Color.blurple(),
    )
    embed.add_field(name="Owner", value=config.OWNER_NAME, inline=True)
    embed.add_field(name="IGN", value=config.IGN_NAME, inline=True)
    embed.add_field(name="Website", value=f"[Visit]({config.SERVER_WEBSITE})", inline=True)
    embed.add_field(name="Discord", value=f"[Join]({config.SERVER_DISCORD})", inline=True)
    embed.set_footer(text="AutoChat Bot • Always watching 👀")
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="stats", description="Show bot response statistics")
async def cmd_stats(interaction: discord.Interaction) -> None:
    trigger_count = sum(
        len(v)
        for v in json.loads(Path("triggers.json").read_text()).values()
    )
    response_count = sum(len(v) for v in RESPONSES.values())
    embed = discord.Embed(title="📊 Bot Stats", color=discord.Color.gold())
    embed.add_field(name="Triggers", value=f"{trigger_count:,}", inline=True)
    embed.add_field(name="Responses", value=f"{response_count:,}", inline=True)
    embed.add_field(name="Categories", value=str(len(RESPONSES)), inline=True)
    embed.add_field(name="Cooldown", value=f"{config.RESPONSE_COOLDOWN}s", inline=True)
    embed.add_field(name="Servers", value=str(len(bot.guilds)), inline=True)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="ping", description="Check bot latency")
async def cmd_ping(interaction: discord.Interaction) -> None:
    latency = round(bot.latency * 1000)
    await interaction.response.send_message(f"🏓 Pong! **{latency}ms**")


# ─── /chat command group ──────────────────────────────────────────────────────

chat_group = app_commands.Group(
    name="chat",
    description="Control which channels the bot responds in",
    default_permissions=discord.Permissions(manage_channels=True),
)


def _mode_label(mode: str) -> str:
    return {"all": "✅ All channels", "whitelist": "📋 Whitelist", "blacklist": "🚫 Blacklist"}.get(mode, mode)


@chat_group.command(name="enable", description="Enable the bot in this channel (adds to whitelist / removes from blacklist)")
async def chat_enable(interaction: discord.Interaction) -> None:
    if not interaction.guild:
        await interaction.response.send_message("This command only works in servers.", ephemeral=True)
        return

    db: Database = bot.db
    mode = db.get_chat_mode(interaction.guild.id)

    if mode == "all":
        await interaction.response.send_message(
            f"✅ The bot already responds in **all channels**.\n"
            f"Use `/chat blacklist` first to restrict channels, then enable/disable specific ones.",
            ephemeral=True,
        )
        return

    if mode == "whitelist":
        db.add_channel_to_list(interaction.guild.id, interaction.channel.id)
        await interaction.response.send_message(
            f"✅ **#{interaction.channel.name}** added to the **whitelist** — bot will respond here.",
            ephemeral=True,
        )
    elif mode == "blacklist":
        db.remove_channel_from_list(interaction.guild.id, interaction.channel.id)
        await interaction.response.send_message(
            f"✅ **#{interaction.channel.name}** removed from the **blacklist** — bot will now respond here.",
            ephemeral=True,
        )


@chat_group.command(name="disable", description="Disable the bot in this channel (adds to blacklist / removes from whitelist)")
async def chat_disable(interaction: discord.Interaction) -> None:
    if not interaction.guild:
        await interaction.response.send_message("This command only works in servers.", ephemeral=True)
        return

    db: Database = bot.db
    mode = db.get_chat_mode(interaction.guild.id)

    if mode == "all":
        await interaction.response.send_message(
            f"⚠️ Currently in **all channels** mode.\n"
            f"Use `/chat blacklist` to switch to blacklist mode, then disable specific channels.",
            ephemeral=True,
        )
        return

    if mode == "whitelist":
        db.remove_channel_from_list(interaction.guild.id, interaction.channel.id)
        await interaction.response.send_message(
            f"🚫 **#{interaction.channel.name}** removed from the **whitelist** — bot won't respond here.",
            ephemeral=True,
        )
    elif mode == "blacklist":
        db.add_channel_to_list(interaction.guild.id, interaction.channel.id)
        await interaction.response.send_message(
            f"🚫 **#{interaction.channel.name}** added to the **blacklist** — bot will ignore this channel.",
            ephemeral=True,
        )


@chat_group.command(name="whitelist", description="Switch to WHITELIST mode — bot only responds in channels you enable")
async def chat_whitelist(interaction: discord.Interaction) -> None:
    if not interaction.guild:
        await interaction.response.send_message("This command only works in servers.", ephemeral=True)
        return

    bot.db.clear_channel_list(interaction.guild.id)
    bot.db.set_chat_mode(interaction.guild.id, "whitelist")
    await interaction.response.send_message(
        "📋 **Whitelist mode** activated.\n"
        "The bot will now **only** respond in channels you explicitly enable.\n"
        "Use `/chat enable` in each channel you want the bot active in.",
        ephemeral=True,
    )


@chat_group.command(name="blacklist", description="Switch to BLACKLIST mode — bot responds everywhere except disabled channels")
async def chat_blacklist(interaction: discord.Interaction) -> None:
    if not interaction.guild:
        await interaction.response.send_message("This command only works in servers.", ephemeral=True)
        return

    bot.db.clear_channel_list(interaction.guild.id)
    bot.db.set_chat_mode(interaction.guild.id, "blacklist")
    await interaction.response.send_message(
        "🚫 **Blacklist mode** activated.\n"
        "The bot responds in **all channels** except ones you disable.\n"
        "Use `/chat disable` in any channel you want the bot to ignore.",
        ephemeral=True,
    )


@chat_group.command(name="reset", description="Reset to ALL mode — bot responds in every channel")
async def chat_reset(interaction: discord.Interaction) -> None:
    if not interaction.guild:
        await interaction.response.send_message("This command only works in servers.", ephemeral=True)
        return

    bot.db.clear_channel_list(interaction.guild.id)
    bot.db.set_chat_mode(interaction.guild.id, "all")
    await interaction.response.send_message(
        "✅ **All channels** mode restored — the bot will respond everywhere again.",
        ephemeral=True,
    )


@chat_group.command(name="status", description="Show current channel configuration for this server")
async def chat_status(interaction: discord.Interaction) -> None:
    if not interaction.guild:
        await interaction.response.send_message("This command only works in servers.", ephemeral=True)
        return

    db: Database = bot.db
    mode = db.get_chat_mode(interaction.guild.id)
    listed_ids = db.get_listed_channel_ids(interaction.guild.id)

    embed = discord.Embed(title="💬 Chat Channel Config", color=discord.Color.blurple())
    embed.add_field(name="Mode", value=_mode_label(mode), inline=False)

    if mode == "all":
        embed.add_field(
            name="Status",
            value="Bot responds in **all channels**. Use `/chat whitelist` or `/chat blacklist` to restrict.",
            inline=False,
        )
    elif listed_ids:
        channel_mentions = []
        for cid in listed_ids:
            ch = interaction.guild.get_channel(int(cid))
            channel_mentions.append(ch.mention if ch else f"`{cid}` (deleted)")

        label = "Enabled channels" if mode == "whitelist" else "Blocked channels"
        embed.add_field(name=label, value="\n".join(channel_mentions) or "None", inline=False)
    else:
        hint = (
            "No channels whitelisted yet — use `/chat enable` in a channel."
            if mode == "whitelist"
            else "No channels blacklisted — bot responds everywhere."
        )
        embed.add_field(name="Channels", value=hint, inline=False)

    embed.set_footer(text="Manage channels: /chat enable | /chat disable | /chat reset")
    await interaction.response.send_message(embed=embed, ephemeral=True)


bot.tree.add_command(chat_group)


# ─── Entry point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    if not config.BOT_TOKEN:
        log.error("DISCORD_BOT_TOKEN is not set! Add it to your environment secrets.")
        raise SystemExit(1)
    log.info("Starting AutoChat Bot …")
    bot.run(config.BOT_TOKEN, log_handler=None)
