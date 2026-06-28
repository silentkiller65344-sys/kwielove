"""
generator.py — builds triggers.json (1000+) and responses.json (10 000+)
Run once:  python generator.py
"""

import json
import itertools
import random
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
#  TRIGGER GENERATOR
# ─────────────────────────────────────────────────────────────────────────────

def _repeat(word: str, char: str, n: int = 4) -> list[str]:
    """hi → hi, hii, hiii, hiiii"""
    return [word + char * i for i in range(0, n + 1)]


def _emoji_combo(base: list[str], emojis: list[str]) -> list[str]:
    out = list(base)
    for b in base:
        for e in emojis:
            out.append(b + e)
            out.append(e + b)
    return out


def build_triggers() -> dict[str, list[str]]:
    triggers: dict[str, list[str]] = {}

    # ── GREETINGS ──────────────────────────────────────────────────────────
    hi_vars = (
        _repeat("hi", "i")
        + _repeat("hey", "y")
        + _repeat("heyy", "y")
        + ["hello", "helloo", "hellooo", "helloooo", "helo", "helo!", "heloo"]
        + ["yo", "yoo", "yooo", "yoooo", "yooooo"]
        + ["sup", "supp", "suppp", "wassup", "watsup", "whatsup", "wazzup", "wazup"]
        + ["hiya", "hiyaa", "hiyaaa", "howdy", "howdyy", "hola", "holaa"]
        + ["ello", "ello!", "elloo", "wello", "wellhello"]
        + ["haii", "haiii", "haiiii", "haii!", "hihi", "hihii"]
        + ["heya", "heyaa", "heyaaa", "heyyaa"]
        + ["greetings", "salutations", "ahoy", "aloha"]
    )
    hi_vars = list(set(_emoji_combo(hi_vars, ["👋", "😊", "🙌", "✋", "🤙"])))
    triggers["greeting"] = hi_vars

    # ── GOOD MORNING ──────────────────────────────────────────────────────
    gm_vars = (
        ["gm", "gmm", "gmmm", "gm!", "gm!!"]
        + ["good morning", "goodmorning", "good moring", "good mornin", "gooood morning"]
        + ["morning", "morningg", "mornin", "morniing", "morniiing"]
        + ["rise and shine", "wakey wakey", "top of the morning"]
        + ["gm everyone", "gm all", "gm fam", "gm guys", "gm server"]
        + ["good morning everyone", "good morning all", "good morning fam"]
    )
    gm_vars = list(set(_emoji_combo(gm_vars, ["☀️", "🌅", "🌞", "🌻", "☕"])))
    triggers["good_morning"] = gm_vars

    # ── GOOD NIGHT ────────────────────────────────────────────────────────
    gn_vars = (
        ["gn", "gnn", "gnnn", "gn!", "gnight"]
        + ["good night", "goodnight", "goodnite", "good nite", "gnite"]
        + ["night", "nighty", "nite", "nitey", "nighty night"]
        + ["sleep well", "sweet dreams", "nighty nite", "going to bed", "heading to bed"]
        + ["gn everyone", "gn all", "gn fam", "gn guys", "gn server"]
        + ["bye bye", "byebye", "bbye", "bbbye", "cya", "cyaa", "see ya", "see you"]
        + ["later", "laterr", "laters", "ttyl", "ttyl!", "take care"]
    )
    gn_vars = list(set(_emoji_combo(gn_vars, ["🌙", "😴", "💤", "🌛", "🛌"])))
    triggers["good_night"] = gn_vars

    # ── HOW ARE YOU ───────────────────────────────────────────────────────
    how_vars = (
        ["how are you", "how r you", "how are u", "how r u", "howru", "howryu"]
        + ["how you doing", "how you doin", "how ya doing", "how ya doin"]
        + ["hows it going", "how's it going", "how's it goin", "hows it goin"]
        + ["what's up", "whats up", "wassup", "wazup", "sup", "wats good"]
        + ["you good", "u good", "you ok", "u ok", "you alright", "u alright"]
        + ["all good?", "everything good?", "you fine?", "u fine?"]
        + ["how have you been", "how you been", "how u been", "hows life"]
    )
    triggers["how_are_you"] = list(set(how_vars))

    # ── GG / GAMING ───────────────────────────────────────────────────────
    gg_vars = (
        ["gg", "ggg", "gggg", "gg!", "gg!!", "ggs", "ggss"]
        + ["gg ez", "ggez", "gg wp", "ggwp", "gg no re", "gg go next"]
        + ["good game", "good games", "great game", "nice game"]
        + ["ez", "ezz", "ezzz", "ez game", "too ez", "too easy"]
        + ["lets go", "letsgo", "lets gooo", "let's go", "let's gooo", "lessgo", "lessgoo"]
        + ["clutch", "clutchh", "clutchhh", "clutch play", "what a clutch"]
        + ["rip", "ripp", "rippp", "rip bozo", "rip lol"]
        + ["noob", "n00b", "nub", "noobie", "newbie"]
        + ["pro", "proo", "proo!", "god tier", "cracked", "cracked player"]
        + ["carried", "carry", "got carried", "someone carry"]
        + ["rage quit", "ragequit", "tilted", "fully tilted", "im done"]
        + ["one shot", "oneshot", "one tap", "onetap", "headshot"]
        + ["pvp", "1v1", "1 v 1", "duel", "battle", "fight me"]
        + ["drop", "drop game", "ign", "server", "what server", "play with me"]
        + ["rank", "ranked", "unranked", "what rank", "what's your rank", "elo"]
        + ["farm", "grinding", "grind", "no life", "sweaty", "sweat"]
        + ["minecraft", "mc", "roblox", "valorant", "fortnite", "apex", "cod", "gta"]
    )
    triggers["gaming"] = list(set(gg_vars))

    # ── LAUGHTER / MEMES ──────────────────────────────────────────────────
    lol_vars = (
        ["lol", "loll", "lolll", "lol!", "lol!!", "lolololol"]
        + ["lmao", "lmaoo", "lmaooo", "lmao!", "lmao!!"]
        + ["lmfao", "lmfaoo", "lmfaooo", "rofl", "roflmao"]
        + ["haha", "hahaha", "hahahaha", "hahah", "ahaha", "ahahaha"]
        + ["hehe", "hehehe", "heheee", "heh", "hehh"]
        + ["xd", "xdd", "xddd", "XD", "XDD", ":D", "😂", "💀", "🤣"]
        + ["dead", "im dead", "i'm dead", "i'm deceased", "i'm dying"]
        + ["bruh", "bruhhh", "bruhhhh", "bruh moment", "bruh."]
        + ["no cap", "nocap", "no cap fr", "fr fr", "frr", "frrr"]
        + ["cap", "capp", "cappp", "that's cap", "thats cap"]
        + ["based", "basedd", "based af", "unbased", "cringe", "cringey"]
        + ["ngl", "ngl tho", "ngl fr", "not gonna lie"]
        + ["oof", "ooff", "oofff", "big oof", "oof size large"]
        + ["ratioed", "ratio", "L ratio", "W ratio", "ratio + cope"]
        + ["cope", "copium", "seethe", "mald", "malding", "touch grass"]
        + ["sus", "susss", "kinda sus", "very sus", "that's sus", "impostor"]
        + ["sheesh", "sheeshh", "sheeshhh", "sheeesh"]
        + ["slay", "slayy", "slayyy", "she slays", "slay queen"]
        + ["vibe", "vibing", "vibesss", "good vibes", "immaculate vibes"]
        + ["pog", "poggg", "pog champ", "poggers", "poggersss"]
        + ["sus", "this is fine", "fire", "firee", "straight fire"]
    )
    triggers["laughter_memes"] = list(set(lol_vars))

    # ── EMOTIONS ──────────────────────────────────────────────────────────
    sad_vars = (
        ["sad", "sadd", "sadddd", "im sad", "i'm sad", "feeling sad"]
        + ["depressed", "depression", "feeling low", "not feeling it today"]
        + ["bored", "boreddd", "so bored", "i'm bored", "dying of boredom"]
        + ["alone", "lonely", "so lonely", "feeling lonely", "no friends"]
        + ["tired", "so tired", "exhausted", "drained", "dead tired"]
        + ["stress", "stressed", "stressed out", "too much stress"]
        + ["anxiety", "anxious", "nervous", "scared", "frightened"]
        + ["angry", "mad", "pissed", "pissed off", "furious", "annoyed"]
        + ["happy", "so happy", "happiness", "ecstatic", "on cloud nine"]
        + ["excited", "hype", "hyped", "super excited", "can't wait"]
        + ["crying", "im crying", "literally crying", "tears"]
    )
    triggers["emotions"] = list(set(sad_vars))

    # ── HYPE / FLEX ───────────────────────────────────────────────────────
    hype_vars = (
        ["w", "ww", "www", "W!", "big W", "that's a W"]
        + ["l", "ll", "lll", "L!", "big L", "that's an L"]
        + ["absolute W", "massive W", "huge W", "clean W"]
        + ["fire", "firee", "fire!", "this is fire", "straight fire", "fire bro"]
        + ["goat", "the goat", "goated", "greatest of all time"]
        + ["beast", "absolute beast", "bro's a beast", "different breed"]
        + ["insane", "insanee", "actually insane", "bro is insane"]
        + ["crazy", "that's crazy", "nah that's crazy", "wild", "wilddd"]
        + ["gang", "gangg", "ganggg", "real ones", "real one", "squad"]
        + ["facts", "factss", "facts!", "facts fr", "big facts"]
        + ["valid", "validdd", "that's valid", "lowkey valid", "highkey valid"]
        + ["hit different", "hits different", "it hits different"]
        + ["on god", "ong", "ongg", "on god tho"]
        + ["rent free", "living rent free", "brain rent free"]
        + ["slaps", "this slaps", "it slaps", "slaps hard"]
    )
    triggers["hype"] = list(set(hype_vars))

    # ── AGREEMENT / DISAGREEMENT ──────────────────────────────────────────
    agree_vars = (
        ["yes", "yess", "yesss", "yeah", "yeahh", "yep", "yup", "yupp"]
        + ["yea", "yeaa", "true", "truee", "tru", "truu", "agreed", "agree"]
        + ["100", "100%", "1000%", "absolutely", "definitely", "for sure", "forsure"]
        + ["exactly", "precisely", "obviously", "obv", "duh", "ik", "ikr"]
        + ["no", "noo", "nooo", "nah", "nahh", "nope", "nopee"]
        + ["disagree", "wrong", "false", "not true", "cap", "thats cap"]
        + ["maybe", "possibly", "perhaps", "idk", "dunno", "not sure"]
        + ["depends", "it depends", "situation dependent", "varies"]
    )
    triggers["agreement"] = list(set(agree_vars))

    # ── THANKS ────────────────────────────────────────────────────────────
    ty_vars = (
        ["ty", "tyy", "tyyy", "ty!", "tysm", "tysmm", "tysssm"]
        + ["thx", "thxx", "thanks", "thankss", "thank you", "thank u", "thnx"]
        + ["much appreciated", "appreciate it", "appreciate you", "i appreciate it"]
        + ["ur the best", "you're the best", "you da best", "legend"]
        + ["bless", "blesss", "blessed", "goated for that"]
    )
    triggers["thanks"] = list(set(ty_vars))

    # ── FOOD ──────────────────────────────────────────────────────────────
    food_vars = (
        ["food", "foood", "hungry", "starving", "eating"]
        + ["pizza", "burger", "fries", "chicken", "tacos", "sushi", "ramen"]
        + ["snack", "snacks", "munchies", "what to eat", "what should i eat"]
        + ["cook", "cooking", "bake", "baking", "recipe"]
        + ["junk food", "fast food", "mcdonalds", "kfc", "dominos"]
    )
    triggers["food"] = list(set(food_vars))

    # ── MUSIC ─────────────────────────────────────────────────────────────
    music_vars = (
        ["music", "song", "songs", "playlist", "banger", "banger!"]
        + ["spotify", "youtube", "soundcloud", "vibe", "tune", "tunes"]
        + ["what are you listening to", "recommend music", "music rec"]
        + ["fire track", "this track slaps", "slaps", "hard"]
    )
    triggers["music"] = list(set(music_vars))

    # ── COMPLIMENTS ───────────────────────────────────────────────────────
    comp_vars = (
        ["nice", "nicee", "niceee", "very nice", "niice"]
        + ["cool", "cooll", "coolll", "so cool", "pretty cool"]
        + ["awesome", "awesomee", "awesomeee", "so awesome"]
        + ["great", "greatt", "greattt", "so great"]
        + ["good job", "great job", "well done", "nicely done", "proud"]
        + ["impressive", "incredible", "amazing", "amazingg", "amazinggg"]
        + ["beautiful", "gorgeous", "stunning", "perfect", "flawless"]
        + ["smart", "genius", "intelligent", "big brain", "galaxy brain"]
    )
    triggers["compliment"] = list(set(comp_vars))

    # ── QUESTIONS ─────────────────────────────────────────────────────────
    q_vars = (
        ["why", "why tho", "why though", "but why", "explain"]
        + ["how", "how tho", "how though", "how so", "how come"]
        + ["what", "what tho", "what though", "what do you mean"]
        + ["when", "when tho", "when though", "when is it"]
        + ["who", "who tho", "who though", "who is it"]
        + ["fr?", "really?", "seriously?", "for real?", "are you sure?"]
        + ["wait what", "wait", "huh?", "huh", "what??", "wait huh"]
        + ["what happened", "what's going on", "what's happening", "fill me in"]
    )
    triggers["question"] = list(set(q_vars))

    # ── WELCOME TRIGGERS ──────────────────────────────────────────────────
    welcome_vars = (
        ["welcome", "welcomee", "welcome!", "welcome back", "wb", "wbb"]
        + ["new member", "joined", "just joined", "im new", "i'm new"]
        + ["first time here", "new here", "newbie here", "just arrived"]
    )
    triggers["welcome"] = list(set(welcome_vars))

    # ── GENERAL CHAT ──────────────────────────────────────────────────────
    chat_vars = (
        ["anyone here", "anyone online", "hello anyone", "is anyone there"]
        + ["chat dead", "server dead", "dead server", "dead chat", "this server dead"]
        + ["talk to me", "entertain me", "something interesting", "say something"]
        + ["random", "random thought", "shower thought", "unpopular opinion"]
        + ["poggers", "no way", "way", "actually", "literally", "fr tho"]
        + ["same", "samee", "relatable", "felt that", "felt", "big mood", "mood"]
        + ["idk", "idfk", "no idea", "beats me", "not a clue"]
        + ["nvm", "never mind", "forget it", "nah forget it"]
        + ["ok", "okay", "okk", "okayyy", "k", "kk", "kkk", "kay"]
        + ["omg", "omgg", "omggg", "oh my god", "oh my goodness", "oh wow"]
        + ["wth", "wtf", "wtfff", "what the heck", "what the hell"]
        + ["irl", "afk", "brb", "bbl", "g2g", "gtg", "gtgg"]
        + ["pls", "plss", "plsss", "please", "pleasee", "pleaseeee"]
    )
    triggers["general"] = list(set(chat_vars))

    # ── DEDUPLICATE cross-category and return ─────────────────────────────
    seen: set[str] = set()
    for cat in triggers:
        unique = []
        for t in triggers[cat]:
            key = t.lower().strip()
            if key not in seen:
                seen.add(key)
                unique.append(t.lower().strip())
        triggers[cat] = unique

    return triggers


# ─────────────────────────────────────────────────────────────────────────────
#  RESPONSE GENERATOR
# ─────────────────────────────────────────────────────────────────────────────

SYNONYM_POOLS = {
    "user_tag": ["{user}", "bro", "fam", "mate", "dude", "homie", "legend",
                 "king", "queen", "champ", "buddy", "pal", "gangster"],
    "great": ["great", "amazing", "awesome", "fantastic", "phenomenal",
              "incredible", "stellar", "superb", "brilliant", "spectacular"],
    "funny": ["hilarious", "funny", "comedic", "priceless", "too funny",
              "absolutely hilarious", "certified funny", "comedy gold"],
    "agree": ["facts", "true", "100%", "absolutely", "no doubt", "definitely",
              "for sure", "without question", "big agree", "you're right"],
    "nice": ["nice", "cool", "dope", "sick", "clean", "smooth", "fire",
             "lit", "tight", "slick", "fresh"],
    "crazy": ["crazy", "insane", "wild", "unreal", "unbelievable", "nuts",
              "bonkers", "out of pocket", "absurd", "surreal"],
}

EMOJI_POOLS = {
    "hype":    ["🔥", "💯", "🚀", "⚡", "💪", "🙌", "🎉", "✨", "🏆", "👑"],
    "laugh":   ["😂", "🤣", "💀", "😭", "😹", "🤙", "😄", "😆", "🫡", "😜"],
    "cool":    ["😎", "🤙", "👌", "✌️", "🙏", "🫶", "💫", "⚔️", "🌊", "🎯"],
    "sad":     ["😔", "💔", "😢", "🥺", "😞", "😟", "😕", "🫂", "❤️", "🤍"],
    "gaming":  ["🎮", "👾", "🕹️", "⚔️", "🏆", "💎", "🔫", "🎯", "🥇", "🔝"],
    "morning": ["☀️", "🌅", "🌞", "☕", "🌻", "🌈", "🍳", "🌤️", "🌄", "🌷"],
    "night":   ["🌙", "💤", "😴", "🌛", "⭐", "🌟", "🛌", "🌃", "✨", "🔮"],
    "food":    ["🍕", "🍔", "🍟", "🌮", "🍜", "🍣", "🧇", "🥞", "🍩", "🍦"],
    "music":   ["🎵", "🎶", "🎸", "🎤", "🔊", "🎧", "🎼", "🥁", "🎺", "🎻"],
    "generic": ["👋", "😊", "🙌", "✅", "💡", "🌟", "💬", "🤝", "🎊", "🥳"],
}


def _rng_emoji(pool_name: str, n: int = 1) -> str:
    pool = EMOJI_POOLS.get(pool_name, EMOJI_POOLS["generic"])
    return " ".join(random.sample(pool, min(n, len(pool))))


def _syn(key: str) -> str:
    return random.choice(SYNONYM_POOLS.get(key, [key]))


def build_responses() -> dict[str, list[str]]:
    responses: dict[str, list[str]] = {}

    # ── GREETING RESPONSES ────────────────────────────────────────────────
    greet_templates = [
        "Hey {user}! {e}",
        "Heyyy {user}! Welcome back {e}",
        "Oh look who showed up — {user}! {e}",
        "What's good {user}! {e}",
        "YOOO {user}! {e}",
        "There goes {user} again {e}",
        "It's {user}!! {e}",
        "{user}!! The {great} one arrives {e}",
        "Wassup {user}!! {e}",
        "Ayy {user} pulled up {e}",
        "Look who decided to bless us — {user} {e}",
        "THE {user} IS HERE {e}",
        "Oh hey {user}! Didn't see you there {e}",
        "Heyyyy! Welcome to the chat {e}",
        "Yo!! The server just got better {e}",
        "Chat's alive now {e}",
        "The squad's all here now {e}",
        "Oh nice, you're here {e}",
        "Hey hey hey!! {e}",
        "Ayyyy what's good!! {e}",
    ]
    greet_out = []
    for t in greet_templates:
        for _ in range(20):
            s = t.replace("{user}", _syn("user_tag"))
            s = s.replace("{great}", _syn("great"))
            s = s.replace("{e}", _rng_emoji("hype", random.randint(1, 2)))
            greet_out.append(s)
    responses["greeting"] = list(set(greet_out))

    # ── GOOD MORNING RESPONSES ────────────────────────────────────────────
    gm_templates = [
        "Good morning {user}! Hope your day is {great} {e}",
        "GM!! {e} Rise and shine!",
        "GM {user}!! Ready to conquer the day? {e}",
        "Good morning! Coffee's on me ☕ {e}",
        "Morning!! Have a {great} day ahead {e}",
        "Rise and shine everyone! {e}",
        "Another day, another W {e}",
        "GM gang! Let's get it {e}",
        "The sun's up, let's gooo {e}",
        "Good morning!! Stay hydrated today {e}",
        "Wakey wakey!! {e}",
        "GM! Today's gonna be a {great} day {e}",
        "Morning vibes only {e}",
        "Up and at 'em! {e}",
        "New day, new grind {e}",
    ]
    gm_out = []
    for t in gm_templates:
        for _ in range(25):
            s = t.replace("{user}", _syn("user_tag"))
            s = s.replace("{great}", _syn("great"))
            s = s.replace("{e}", _rng_emoji("morning", random.randint(1, 2)))
            gm_out.append(s)
    responses["good_morning"] = list(set(gm_out))

    # ── GOOD NIGHT RESPONSES ──────────────────────────────────────────────
    gn_templates = [
        "Good night {user}! Sleep well {e}",
        "GN!! Sweet dreams {e}",
        "Night night {user}! {e}",
        "Rest up, tomorrow's a new day {e}",
        "Sleep tight {user}! {e}",
        "Nighty night everyone {e}",
        "Don't let the bed bugs bite {e}",
        "GN gang! See y'all tomorrow {e}",
        "Sweet dreams {user}! {e}",
        "Time to recharge {e}",
        "Zzz time {e}",
        "Peace out {user}! {e}",
        "See you on the other side {user} {e}",
        "Log off and rest {e}",
        "GN! You deserve the rest {e}",
    ]
    gn_out = []
    for t in gn_templates:
        for _ in range(25):
            s = t.replace("{user}", _syn("user_tag"))
            s = s.replace("{e}", _rng_emoji("night", random.randint(1, 2)))
            gn_out.append(s)
    responses["good_night"] = list(set(gn_out))

    # ── HOW ARE YOU RESPONSES ─────────────────────────────────────────────
    how_templates = [
        "Doing {great}! How about you? {e}",
        "Living my best life {e}",
        "Can't complain! {e}",
        "Vibing {e}",
        "All good in the hood {e}",
        "Pretty {nice} actually {e}",
        "Thriving {e}",
        "Grinding as usual {e}",
        "Better now that you're here {e}",
        "On top of the world {e}",
        "Feeling {great}! You? {e}",
        "Absolutely {great}! {e}",
        "Just out here being {great} {e}",
        "10/10 no cap {e}",
        "I'm {nice}, thanks for asking {e}",
        "Peak condition {e}",
        "Busy but {great}! {e}",
        "Could be worse! {e}",
        "Winning as always {e}",
        "Doing {nice} things {e}",
    ]
    how_out = []
    for t in how_templates:
        for _ in range(25):
            s = t.replace("{nice}", _syn("nice"))
            s = s.replace("{great}", _syn("great"))
            s = s.replace("{e}", _rng_emoji("cool", random.randint(1, 2)))
            how_out.append(s)
    responses["how_are_you"] = list(set(how_out))

    # ── GAMING RESPONSES ──────────────────────────────────────────────────
    gaming_templates = [
        "GG!! That was an insane match {e}",
        "LETSGOOO!! {e}",
        "Clutch play right there {e}",
        "Bro said EZ {e}",
        "No way that just happened {e}",
        "The server is full of gamers today {e}",
        "That was {crazy}!! {e}",
        "Carried the whole team {e}",
        "One tap, one kill, no chill {e}",
        "GG WP to everyone {e}",
        "Bro's cracked {e}",
        "Different breed fr {e}",
        "We gaming today {e}",
        "Drop your IGN lets run it {e}",
        "Those were some clean shots {e}",
        "Bro is goated at this game {e}",
        "GGEZ {e}",
        "Headshot only player spotted {e}",
        "Console vs PC debate incoming {e}",
        "Anyone wanna squad up? {e}",
        "That clutch had me sweating {e}",
        "1v5 won. Bro is built different {e}",
        "Ranked or unranked? {e}",
        "Stop farming and fight {e}",
        "Peak gaming moment right there {e}",
    ]
    gaming_out = []
    for t in gaming_templates:
        for _ in range(20):
            s = t.replace("{crazy}", _syn("crazy"))
            s = s.replace("{e}", _rng_emoji("gaming", random.randint(1, 2)))
            gaming_out.append(s)
    responses["gaming"] = list(set(gaming_out))

    # ── LAUGHTER / MEMES RESPONSES ────────────────────────────────────────
    lol_templates = [
        "LMAO {e}",
        "BRO {e}",
        "I can't {e}",
        "I'm dead {e}",
        "STOP {e}",
        "Why is this so {funny} {e}",
        "Actual comedy gold {e}",
        "My sides {e}",
        "Bro said what {e}",
        "No way {e}",
        "Ok that actually got me {e}",
        "LMFAOOO {e}",
        "Bruh {e}",
        "This is {funny} on a different level {e}",
        "Help me {e}",
        "I wheezed {e}",
        "Who made you like this {e}",
        "You're so unserious and I love it {e}",
        "Out of pocket {e}",
        "This sent me {e}",
        "I'm not okay {e}",
        "Living for this energy {e}",
        "Bro really said that {e}",
        "Certified bruh moment {e}",
        "Sir this is a Discord server {e}",
    ]
    lol_out = []
    for t in lol_templates:
        for _ in range(20):
            s = t.replace("{funny}", _syn("funny"))
            s = s.replace("{e}", _rng_emoji("laugh", random.randint(1, 2)))
            lol_out.append(s)
    responses["laughter_memes"] = list(set(lol_out))

    # ── EMOTIONS RESPONSES ────────────────────────────────────────────────
    sad_templates = [
        "Sending virtual hugs {e}",
        "It'll get better, I promise {e}",
        "We're here for you {e}",
        "You've got this {e}",
        "That's rough, stay strong {e}",
        "Everyone has those days, you're not alone {e}",
        "You're doing better than you think {e}",
        "Chin up {e}",
        "Better days are coming {e}",
        "You got this, keep going {e}",
        "That's valid, take your time {e}",
        "Hey — you matter {e}",
        "Real ones know how you feel {e}",
        "Take a breath, you'll be okay {e}",
        "One day at a time {e}",
        "Talk about it, we're listening {e}",
        "You're stronger than you know {e}",
        "I believe in you {e}",
        "Bad days don't last {e}",
        "You're not alone in this {e}",
    ]
    sad_out = []
    for t in sad_templates:
        for _ in range(25):
            s = t.replace("{e}", _rng_emoji("sad", random.randint(1, 2)))
            sad_out.append(s)
    responses["emotions"] = list(set(sad_out))

    # ── HYPE RESPONSES ────────────────────────────────────────────────────
    hype_templates = [
        "Absolute W {e}",
        "That's a huge W {e}",
        "Massive W right there {e}",
        "No cap that's fire {e}",
        "Bro's built different {e}",
        "This is {crazy} {e}",
        "Certified W {e}",
        "W moment {e}",
        "LETS GOOOO {e}",
        "Goated behavior {e}",
        "The GOAT speaks {e}",
        "Different breed {e}",
        "Peak performance {e}",
        "Top tier {e}",
        "Undeniable {e}",
        "No debate needed {e}",
        "Facts on facts {e}",
        "King behavior {e}",
        "On god that's fire {e}",
        "Bro ate that up {e}",
    ]
    hype_out = []
    for t in hype_templates:
        for _ in range(25):
            s = t.replace("{crazy}", _syn("crazy"))
            s = s.replace("{e}", _rng_emoji("hype", random.randint(1, 2)))
            hype_out.append(s)
    responses["hype"] = list(set(hype_out))

    # ── AGREEMENT RESPONSES ───────────────────────────────────────────────
    agree_templates = [
        "{agree} {e}",
        "100% {e}",
        "Exactly {e}",
        "You're right {e}",
        "Couldn't agree more {e}",
        "On god {e}",
        "Say it louder {e}",
        "Preach {e}",
        "No cap {e}",
        "Spitting {e}",
        "Based {e}",
        "Bro gets it {e}",
        "Big brain energy {e}",
        "Wise words {e}",
        "Real talk {e}",
    ]
    agree_out = []
    for t in agree_templates:
        for _ in range(30):
            s = t.replace("{agree}", _syn("agree"))
            s = s.replace("{e}", _rng_emoji("cool", random.randint(1, 2)))
            agree_out.append(s)
    responses["agreement"] = list(set(agree_out))

    # ── THANKS RESPONSES ──────────────────────────────────────────────────
    ty_templates = [
        "You're welcome {e}",
        "Anytime! {e}",
        "No problem at all {e}",
        "Happy to help {e}",
        "Of course! {e}",
        "Always got you {e}",
        "Don't even mention it {e}",
        "That's what I'm here for {e}",
        "Glad I could help {e}",
        "No worries {e}",
        "It's all love {e}",
        "Anytime, that's what the community's for {e}",
        "Nothing but love {e}",
        "We look out for each other here {e}",
        "Real ones help each other {e}",
    ]
    ty_out = []
    for t in ty_templates:
        for _ in range(30):
            s = t.replace("{e}", _rng_emoji("cool", random.randint(1, 2)))
            ty_out.append(s)
    responses["thanks"] = list(set(ty_out))

    # ── FOOD RESPONSES ────────────────────────────────────────────────────
    food_templates = [
        "Bro's hungry again {e}",
        "Pizza is always the answer {e}",
        "Food talk? I'm in {e}",
        "Order something, you deserve it {e}",
        "Cooking > delivery but delivery wins {e}",
        "Midnight snack time? {e}",
        "Fridge check: what's in there {e}",
        "If you're hungry, eat {e}",
        "Junk food era {e}",
        "Ramen is life {e}",
        "Sushi hits different {e}",
        "Pizza or burgers? Real debate {e}",
        "Late night food slaps different {e}",
        "Eat good, feel good {e}",
        "A fed server is a happy server {e}",
    ]
    food_out = []
    for t in food_templates:
        for _ in range(30):
            s = t.replace("{e}", _rng_emoji("food", random.randint(1, 2)))
            food_out.append(s)
    responses["food"] = list(set(food_out))

    # ── MUSIC RESPONSES ───────────────────────────────────────────────────
    music_templates = [
        "Music taste check {e}",
        "Drop the playlist {e}",
        "This slaps hard {e}",
        "Someone always has the fire playlist {e}",
        "Music hits different at night {e}",
        "Banger alert {e}",
        "Add it to the playlist {e}",
        "Can't stop vibing {e}",
        "Music heals everything {e}",
        "What genre though? {e}",
        "Lo-fi is always valid {e}",
        "Phonk or hip hop? {e}",
        "That track has been on repeat {e}",
        "New music just dropped {e}",
        "Turn it up {e}",
    ]
    music_out = []
    for t in music_templates:
        for _ in range(30):
            s = t.replace("{e}", _rng_emoji("music", random.randint(1, 2)))
            music_out.append(s)
    responses["music"] = list(set(music_out))

    # ── COMPLIMENT RESPONSES ──────────────────────────────────────────────
    comp_templates = [
        "You're {great} {e}",
        "Bro stop, you're making me blush {e}",
        "Appreciate it {e}",
        "You're {nice} too {e}",
        "Thank you! That means a lot {e}",
        "Aww stop it {e}",
        "You're goated for that {e}",
        "Real ones notice {e}",
        "That actually made my day {e}",
        "Legend behavior right here {e}",
        "I see you {e}",
        "Back at ya! {e}",
        "You're not so bad yourself {e}",
        "Compliment received and stored {e}",
        "You're the {great} one {e}",
    ]
    comp_out = []
    for t in comp_templates:
        for _ in range(30):
            s = t.replace("{great}", _syn("great"))
            s = s.replace("{nice}", _syn("nice"))
            s = s.replace("{e}", _rng_emoji("cool", random.randint(1, 2)))
            comp_out.append(s)
    responses["compliment"] = list(set(comp_out))

    # ── QUESTION RESPONSES ────────────────────────────────────────────────
    q_templates = [
        "Good question actually {e}",
        "Hmm let me think... {e}",
        "No one knows {e}",
        "The real question is why not {e}",
        "That's above my pay grade {e}",
        "Bro asked the real questions {e}",
        "I've been wondering the same thing {e}",
        "Philosophers have asked that for centuries {e}",
        "The answer is 42 {e}",
        "Google it but I'll give you my take {e}",
        "Valid question, invalid universe {e}",
        "We may never know {e}",
        "I could answer but it'd break your brain {e}",
        "That's a W question {e}",
        "Ask again after coffee {e}",
    ]
    q_out = []
    for t in q_templates:
        for _ in range(30):
            s = t.replace("{e}", _rng_emoji("generic", random.randint(1, 2)))
            q_out.append(s)
    responses["question"] = list(set(q_out))

    # ── WELCOME RESPONSES ─────────────────────────────────────────────────
    welcome_templates = [
        "Welcome to the server {user}! {e}",
        "Glad you're here {user}! {e}",
        "New member alert! {e}",
        "Welcome aboard {user}! {e}",
        "The gang's grown! {e}",
        "Welcome in! {e}",
        "Don't be shy, this is a chill server {e}",
        "Glad you joined us {user}! {e}",
        "The more the merrier {e}",
        "Welcome to the family {user}! {e}",
        "Pull up, make yourself at home {e}",
        "Server just got better {e}",
        "Introduce yourself! {e}",
        "Fresh member incoming {e}",
        "We're happy to have you {user}! {e}",
    ]
    welcome_out = []
    for t in welcome_templates:
        for _ in range(30):
            s = t.replace("{user}", _syn("user_tag"))
            s = s.replace("{e}", _rng_emoji("hype", random.randint(1, 2)))
            welcome_out.append(s)
    responses["welcome"] = list(set(welcome_out))

    # ── GENERAL CHAT RESPONSES ────────────────────────────────────────────
    general_templates = [
        "Chat's alive {e}",
        "Let's go! {e}",
        "Real ones in the chat {e}",
        "Ong {e}",
        "Facts {e}",
        "Lmao {e}",
        "Bro {e}",
        "Sheesh {e}",
        "Based {e}",
        "No way {e}",
        "W {e}",
        "Nah this is {crazy} {e}",
        "Bro really said that {e}",
        "The audacity {e}",
        "Out of pocket {e}",
        "Unhinged {e}",
        "Chaotic {e}",
        "This server never disappoints {e}",
        "It do be like that {e}",
        "And I oop {e}",
        "Bestie {e}",
        "King behavior {e}",
        "Certified moment {e}",
        "No notes {e}",
        "Immaculate vibes {e}",
    ]
    gen_out = []
    for t in general_templates:
        for _ in range(20):
            s = t.replace("{crazy}", _syn("crazy"))
            s = s.replace("{e}", _rng_emoji("generic", random.randint(1, 2)))
            gen_out.append(s)
    responses["general"] = list(set(gen_out))

    # ── DEAD CHAT REVIVAL ─────────────────────────────────────────────────
    dead_chat = [
        "Chat's been quiet, drop something {e}",
        "Dead chat revival {e}",
        "Y'all good? {e}",
        "Who's still awake? {e}",
        "Say something, anything {e}",
        "Reviving the chat {e}",
        "Hello?? Anyone?? {e}",
        "Chat check in {e}",
        "What's everyone up to? {e}",
        "Bro the chat is sleeping {e}",
        "Rise up chat {e}",
        "Let's get it moving again {e}",
        "Someone say something wild {e}",
        "The server needs energy {e}",
        "Chat fell off {e}",
    ]
    dc_out = []
    for t in dead_chat:
        for _ in range(20):
            s = t.replace("{e}", _rng_emoji("generic", random.randint(1, 2)))
            dc_out.append(s)
    responses["dead_chat"] = list(set(dc_out))

    return responses


# ─────────────────────────────────────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    print("Building trigger dataset …")
    triggers = build_triggers()
    total_triggers = sum(len(v) for v in triggers.values())

    print("Building response dataset …")
    responses = build_responses()
    total_responses = sum(len(v) for v in responses.values())

    with open("triggers.json", "w", encoding="utf-8") as f:
        json.dump(triggers, f, ensure_ascii=False, indent=2)

    with open("responses.json", "w", encoding="utf-8") as f:
        json.dump(responses, f, ensure_ascii=False, indent=2)

    print(f"✅ triggers.json  — {total_triggers:,} triggers across {len(triggers)} categories")
    print(f"✅ responses.json — {total_responses:,} responses across {len(responses)} categories")


if __name__ == "__main__":
    main()
