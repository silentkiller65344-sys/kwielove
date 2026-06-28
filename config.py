import os

# ─── Bot Core ───────────────────────────────────────────────────────────────
BOT_TOKEN = os.environ.get("DISCORD_BOT_TOKEN", "")
PREFIX_DISABLED = True
COMMAND_PREFIX = "!"          # only used for slash-style optional commands
DEBUG_MODE = os.environ.get("DEBUG_MODE", "false").lower() == "true"

# ─── Cooldowns ──────────────────────────────────────────────────────────────
RESPONSE_COOLDOWN = 5         # seconds per user per channel
DEAD_CHAT_INTERVAL = 300      # seconds of silence before revival message
REACTION_CHANCE = 0.25        # 25 % chance to react with emoji

# ─── Server Identity (used ONLY in welcome / /info) ─────────────────────────
SERVER_WEBSITE   = "https://tyt.netlify.app/"
SERVER_DISCORD   = "https://discord.gg/88QK23zeAu"
OWNER_NAME       = "Bhup3ndra Raj Rawal"
IGN_NAME         = "Bhup3ndra"

# ─── Dataset Paths ───────────────────────────────────────────────────────────
TRIGGERS_FILE  = "triggers.json"
RESPONSES_FILE = "responses.json"

# ─── Database ────────────────────────────────────────────────────────────────
DATABASE_FILE = "database.db"

# ─── Limits ──────────────────────────────────────────────────────────────────
MAX_RESPONSE_HISTORY = 20     # per channel – avoid repeating recent replies
