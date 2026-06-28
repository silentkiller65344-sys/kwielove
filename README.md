# AutoChat Discord Bot 🤖

A fully automated Discord chat engagement bot that responds naturally to messages — no prefix, no commands, just vibes.

## Features

- **Auto-response** to 1000+ trigger variations (greetings, gaming, memes, emotions, and more)
- **10,000+ unique responses** generated at runtime from templates, synonym pools, and emoji combos
- **Natural behavior** — typing simulation, random delays, cooldowns, no spam
- **Dead chat revival** — bot pings quiet channels automatically
- **Welcome/Goodbye** messages for members joining/leaving
- **Slash commands** — `/info`, `/stats`, `/ping`
- **SQLite caching** — fast lookup, anti-repeat response system
- **Rate-limit safe** — per-user per-channel cooldown

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set your bot token
Add `DISCORD_BOT_TOKEN` to your environment (Replit Secrets, Render env vars, etc.)

### 3. Generate datasets (optional — runs automatically on first start)
```bash
python generator.py
```

### 4. Run the bot
```bash
python main.py
```

---

## Deploy on Render.com (24/7 free hosting)

1. Push this folder to GitHub:
   ```bash
   bash github_push.sh https://github.com/yourname/autochat-bot.git
   ```

2. Go to [render.com](https://render.com) → **New → Web Service** → connect your GitHub repo

3. Render auto-detects `render.yaml`. Add `DISCORD_BOT_TOKEN` in the Environment tab.

4. Copy your Render service URL (e.g. `https://autochat-bot.onrender.com`)

---

## Keep Alive with UptimeRobot

Free Render workers sleep after inactivity. UptimeRobot pings the bot to keep it awake:

1. Enable the HTTP keep-alive server: set `KEEP_ALIVE=true` in your Render env vars
2. Go to [uptimerobot.com](https://uptimerobot.com) → **New Monitor**
   - Monitor Type: **HTTP(s)**
   - URL: your Render service URL
   - Interval: **5 minutes**
3. Done — the bot stays online 24/7.

---

## Configuration (`config.py`)

| Variable | Default | Description |
|---|---|---|
| `RESPONSE_COOLDOWN` | `5` | Seconds between replies per user per channel |
| `DEAD_CHAT_INTERVAL` | `300` | Seconds of silence before revival message |
| `REACTION_CHANCE` | `0.25` | Probability of adding an emoji reaction |
| `MAX_RESPONSE_HISTORY` | `20` | Recent responses to avoid repeating |
| `DEBUG_MODE` | `false` | Verbose logging |

Server identity fields (`SERVER_WEBSITE`, `OWNER_NAME`, etc.) are only used in `/info` and welcome messages — never spammed.

---

## Slash Commands

| Command | Description |
|---|---|
| `/info` | Shows server/owner info (ephemeral) |
| `/stats` | Bot stats — trigger count, response count |
| `/ping` | Latency check |

---

## Project Structure

```
discord-bot/
├── main.py          # Bot core + event handlers + slash commands
├── generator.py     # Dataset builder (runs once to create JSON files)
├── matcher.py       # Trigger detection engine
├── database.py      # SQLite caching, cooldowns, history
├── config.py        # All configuration in one place
├── keep_alive.py    # HTTP server for UptimeRobot pings
├── github_push.sh   # One-command GitHub auto-upload
├── render.yaml      # Render.com deployment config
├── Procfile         # For Heroku / Railway compatibility
├── runtime.txt      # Python 3.11 pin
├── requirements.txt
├── triggers.json    # Auto-generated (1000+ triggers)
└── responses.json   # Auto-generated (10,000+ responses)
```

---

**Owner:** Bhup3ndra Raj Rawal | **IGN:** Bhup3ndra  
**Server:** [discord.gg/88QK23zeAu](https://discord.gg/88QK23zeAu) | **Website:** [tyt.netlify.app](https://tyt.netlify.app/)
