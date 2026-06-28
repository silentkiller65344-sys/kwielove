"""
database.py — SQLite caching layer
• Tracks which responses were recently used per channel (anti-repeat)
• Logs interactions for analytics
• Manages cooldown state
"""

from __future__ import annotations

import sqlite3
import time
from pathlib import Path
from typing import Optional

import config


class Database:
    def __init__(self, db_path: str = config.DATABASE_FILE) -> None:
        self._path = db_path
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA synchronous=NORMAL")
        self._create_tables()

    # ─── Schema ──────────────────────────────────────────────────────────────

    def _create_tables(self) -> None:
        cur = self._conn.cursor()

        # Recent response history per channel
        cur.execute("""
            CREATE TABLE IF NOT EXISTS response_history (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                channel_id  TEXT    NOT NULL,
                response    TEXT    NOT NULL,
                used_at     REAL    NOT NULL
            )
        """)
        cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_rh_channel
            ON response_history (channel_id, used_at)
        """)

        # Per-user per-channel cooldowns
        cur.execute("""
            CREATE TABLE IF NOT EXISTS cooldowns (
                user_id     TEXT NOT NULL,
                channel_id  TEXT NOT NULL,
                last_reply  REAL NOT NULL,
                PRIMARY KEY (user_id, channel_id)
            )
        """)

        # Interaction log
        cur.execute("""
            CREATE TABLE IF NOT EXISTS interactions (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id    TEXT,
                channel_id  TEXT,
                user_id     TEXT,
                category    TEXT,
                message     TEXT,
                response    TEXT,
                ts          REAL NOT NULL
            )
        """)

        # Channel activity tracker (for dead-chat revival)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS channel_activity (
                channel_id  TEXT PRIMARY KEY,
                last_msg    REAL NOT NULL
            )
        """)

        # Per-guild channel settings for /chat command
        # mode: 'all' (default) | 'whitelist' | 'blacklist'
        cur.execute("""
            CREATE TABLE IF NOT EXISTS guild_chat_mode (
                guild_id  TEXT PRIMARY KEY,
                mode      TEXT NOT NULL DEFAULT 'all'
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS channel_settings (
                guild_id    TEXT NOT NULL,
                channel_id  TEXT NOT NULL,
                listed      INTEGER NOT NULL DEFAULT 1,
                PRIMARY KEY (guild_id, channel_id)
            )
        """)

        self._conn.commit()

    # ─── Cooldown ─────────────────────────────────────────────────────────────

    def is_on_cooldown(self, user_id: int, channel_id: int) -> bool:
        uid, cid = str(user_id), str(channel_id)
        cur = self._conn.execute(
            "SELECT last_reply FROM cooldowns WHERE user_id=? AND channel_id=?",
            (uid, cid),
        )
        row = cur.fetchone()
        if not row:
            return False
        return (time.time() - row[0]) < config.RESPONSE_COOLDOWN

    def set_cooldown(self, user_id: int, channel_id: int) -> None:
        uid, cid = str(user_id), str(channel_id)
        self._conn.execute(
            """
            INSERT INTO cooldowns (user_id, channel_id, last_reply)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, channel_id) DO UPDATE SET last_reply=excluded.last_reply
            """,
            (uid, cid, time.time()),
        )
        self._conn.commit()

    # ─── Response History ─────────────────────────────────────────────────────

    def get_recent_responses(self, channel_id: int) -> set[str]:
        cid = str(channel_id)
        cur = self._conn.execute(
            """
            SELECT response FROM response_history
            WHERE channel_id=?
            ORDER BY used_at DESC
            LIMIT ?
            """,
            (cid, config.MAX_RESPONSE_HISTORY),
        )
        return {row[0] for row in cur.fetchall()}

    def record_response(self, channel_id: int, response: str) -> None:
        cid = str(channel_id)
        self._conn.execute(
            "INSERT INTO response_history (channel_id, response, used_at) VALUES (?, ?, ?)",
            (cid, response, time.time()),
        )
        # Prune old entries: keep only last MAX_RESPONSE_HISTORY * 2
        self._conn.execute(
            """
            DELETE FROM response_history
            WHERE id NOT IN (
                SELECT id FROM response_history
                WHERE channel_id=?
                ORDER BY used_at DESC
                LIMIT ?
            ) AND channel_id=?
            """,
            (cid, config.MAX_RESPONSE_HISTORY * 2, cid),
        )
        self._conn.commit()

    # ─── Interaction Log ──────────────────────────────────────────────────────

    def log_interaction(
        self,
        *,
        guild_id: Optional[int],
        channel_id: int,
        user_id: int,
        category: str,
        message: str,
        response: str,
    ) -> None:
        self._conn.execute(
            """
            INSERT INTO interactions
              (guild_id, channel_id, user_id, category, message, response, ts)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(guild_id) if guild_id else None,
                str(channel_id),
                str(user_id),
                category,
                message[:500],
                response[:500],
                time.time(),
            ),
        )
        self._conn.commit()

    # ─── Channel Activity ─────────────────────────────────────────────────────

    def update_channel_activity(self, channel_id: int) -> None:
        cid = str(channel_id)
        self._conn.execute(
            """
            INSERT INTO channel_activity (channel_id, last_msg)
            VALUES (?, ?)
            ON CONFLICT(channel_id) DO UPDATE SET last_msg=excluded.last_msg
            """,
            (cid, time.time()),
        )
        self._conn.commit()

    def seconds_since_last_message(self, channel_id: int) -> float:
        cid = str(channel_id)
        cur = self._conn.execute(
            "SELECT last_msg FROM channel_activity WHERE channel_id=?",
            (cid,),
        )
        row = cur.fetchone()
        if not row:
            return float("inf")
        return time.time() - row[0]

    # ─── Channel Settings (/chat command) ────────────────────────────────────

    def get_chat_mode(self, guild_id: int) -> str:
        """Return 'all', 'whitelist', or 'blacklist' for the guild."""
        cur = self._conn.execute(
            "SELECT mode FROM guild_chat_mode WHERE guild_id=?",
            (str(guild_id),),
        )
        row = cur.fetchone()
        return row[0] if row else "all"

    def set_chat_mode(self, guild_id: int, mode: str) -> None:
        self._conn.execute(
            """
            INSERT INTO guild_chat_mode (guild_id, mode) VALUES (?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET mode=excluded.mode
            """,
            (str(guild_id), mode),
        )
        self._conn.commit()

    def add_channel_to_list(self, guild_id: int, channel_id: int) -> None:
        self._conn.execute(
            """
            INSERT INTO channel_settings (guild_id, channel_id, listed)
            VALUES (?, ?, 1)
            ON CONFLICT(guild_id, channel_id) DO UPDATE SET listed=1
            """,
            (str(guild_id), str(channel_id)),
        )
        self._conn.commit()

    def remove_channel_from_list(self, guild_id: int, channel_id: int) -> None:
        self._conn.execute(
            "DELETE FROM channel_settings WHERE guild_id=? AND channel_id=?",
            (str(guild_id), str(channel_id)),
        )
        self._conn.commit()

    def get_listed_channel_ids(self, guild_id: int) -> set[str]:
        cur = self._conn.execute(
            "SELECT channel_id FROM channel_settings WHERE guild_id=? AND listed=1",
            (str(guild_id),),
        )
        return {row[0] for row in cur.fetchall()}

    def is_channel_allowed(self, guild_id: int, channel_id: int) -> bool:
        """
        Returns True if the bot should respond in this channel.
        - mode 'all'       → always allowed
        - mode 'whitelist' → only channels in the list
        - mode 'blacklist' → all channels EXCEPT those in the list
        """
        mode = self.get_chat_mode(guild_id)
        if mode == "all":
            return True
        listed = str(channel_id) in self.get_listed_channel_ids(guild_id)
        if mode == "whitelist":
            return listed
        if mode == "blacklist":
            return not listed
        return True

    def clear_channel_list(self, guild_id: int) -> None:
        self._conn.execute(
            "DELETE FROM channel_settings WHERE guild_id=?",
            (str(guild_id),),
        )
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()
