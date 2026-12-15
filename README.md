🌐 **English** · [فارسی](README.fa.md)

# 🎭 Doostino (دوستینو)

[![Python 3.13+](https://img.shields.io/badge/Python-3.13%2B-blue.svg)](https://www.python.org/)
[![Telethon](https://img.shields.io/badge/Telegram-Telethon%201.40-26A5E4.svg)](https://docs.telethon.dev/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-336791.svg)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/Cache%20%26%20State-Redis%20%2B%20Redis%20OM-DC382D.svg)](https://redis.io/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)](https://www.docker.com/)

**Doostino** is an asynchronous Persian-language Telegram matchmaking and anonymous chat bot built with Python and Telethon, backed by PostgreSQL (SQLAlchemy + Alembic) and Redis (Redis OM + `aioredlock`).

---

## ✨ Features

- **Random & Peer Matchmaking:** Connect users anonymously with optional gender filtering (male, female, all) and same-age peer matching, avoiding recent chat partners and automatically expiring idle search rooms via Redis keyspace notifications.
- **Advanced & Location-Based Search:** Filter and sort users by gender, Iranian provinces/cities (`province_cities.json`), age range, last seen activity, online availability, and geodesic GPS distance (`geopy` + Nominatim geocoding).
- **Real-Time Protected Anonymous Chat:** Bidirectional message relay with reply mapping, reaction forwarding, remote message deletion (`/del`), chat history clearing (`/del_history_<id>`), optional private chat protection, and instant profile lookup.
- **Anonymous Inbox Links:** Unique personal anonymous messaging links (`/start <code>` and `/instagram`) allowing others to send protected anonymous messages stored via Telegram media channels with read notifications and reply support.
- **User Profiles & Social Graph:** Complete profile onboarding (gender, age, Iranian province & city, name, photo, GPS location, custom username) with like/dislike ratings, follow/unfollow, block/unblock, chat requests, direct messages, and standby alerts (notify when a target user comes online or finishes a chat).
- **Coin Economy & Telegram Stars:** Entry prize, profile completion bonus, referral rewards (`/link` with Hashids), and in-app coin purchases powered by Telegram Stars (`XTR`) invoices.
- **Moderation & Silent Mode:** User reporting flow to a dedicated report channel, silent/DND mode (`/silent`), and forced channel membership verification on join.
- **Admin Panel (`/admin` & `/stats`):** Manage admins, forced-join channels, user bans/unbans, user inspection, single/broadcast messaging, dynamic bot settings (rules, help text, bonuses, support URL), and time-filtered bot statistics.

---

## 🧰 Tech Stack

- **Language:** Python (`>=3.13` in `pyproject.toml`; Docker image uses `python:3.11-slim`)
- **Telegram Client:** [Telethon](https://docs.telethon.dev/) (`1.40.0`)
- **Database & Migrations:** PostgreSQL (`psycopg2-binary`), SQLAlchemy (`2.0.41`), Alembic (`1.16.4`)
- **State, Matchmaking & Locking:** Redis (`redis`, `redis-om`, `aioredlock`)
- **Geolocation & Calendar:** `geopy` (Nominatim + geodesic distance), `jdatetime` / `jalali-core`
- **Validation & Utilities:** `pydantic`, `hashids`, `shortuuid`, `python-dotenv`

---

## 📁 Project Structure

```text
dating-telegrambot/
├── .env.example                 # Environment variable template
├── .python-version              # Python version pin (3.13)
├── Dockerfile                   # Container image & startup script
├── docker-compose.yml           # Bot, PostgreSQL, and Redis services
├── kubernetes.yaml              # Simple Kubernetes Deployment & Secret
├── kubernetes-deployment.yaml   # Full K8s manifests (Namespace, ConfigMap, Secret, PVCs, Deployment)
├── pyproject.toml               # Project metadata & dependencies (uv/PEP 621)
├── requirements.txt             # Pip requirements
├── uv.lock                      # Locked dependency graph
└── bot/
    ├── alembic/                 # Database migration scripts & env.py
    ├── alembic.ini              # Alembic configuration
    ├── buttons/                 # Bot commands, reply keyboards, inline & URL buttons
    ├── functions/               # Auth checks, Telethon filters, GPS helpers, Redis chat/step manager
    ├── handlers/                # Event handlers (onboarding, chat, search, profile, Stars payments, admin)
    ├── images/settings/         # Default avatars (boy.png, girl.png) & referral banner (referral.png)
    ├── models/                  # SQLAlchemy models (users, chats, social graph, channels, configs, cities)
    ├── settings/                # Config, DB engine/seed, Telethon client, Persian strings, province_cities.json
    └── main.py                  # Application entrypoint
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.13+ (or 3.11+ when using the provided `Dockerfile`)
- PostgreSQL
- Redis (with keyspace notifications enabled for expired keys, e.g. `notify-keyspace-events Ex`, used by the idle search expiration listener)
- Telegram `API_ID`, `API_HASH` (from [my.telegram.org](https://my.telegram.org)) and `BOT_TOKEN` (from [@BotFather](https://t.me/BotFather))

### Option 1: Local Setup

1. **Clone the repository and enter the directory:**
   ```bash
   git clone https://github.com/Arbabpouri/dating-telegrambot.git
   cd dating-telegrambot
   ```

2. **Create a virtual environment and install dependencies:**
   Using `uv`:
   ```bash
   uv sync
   ```
   Or using `pip`:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   ```bash
   cp .env.example .env
   ```
   Fill in all required values in `.env` (see [Configuration](#-configuration)).

4. **Run database migrations and start the bot:**
   > **Note:** `bot/settings/database.py` and `bot/settings/config.py` resolve `./settings/province_cities.json` and `./images/settings/*` relative to `bot/`, so run commands from inside `bot/`.
   ```bash
   cd bot
   alembic upgrade head
   python main.py
   ```

### Option 2: Docker Compose

1. Create and populate `.env` from `.env.example`.
2. Build and start the bot, PostgreSQL, and Redis containers:
   ```bash
   docker compose up -d --build
   ```
   The container startup script automatically runs `alembic upgrade head` inside `/app/bot` and starts `python /app/bot/main.py`.

### Option 3: Kubernetes

Two deployment manifests are included:
- `kubernetes.yaml` — basic `Deployment` + `Secret`.
- `kubernetes-deployment.yaml` — full setup with `Namespace` (`doostino-bot`), `ConfigMap`, `Secret`, `PersistentVolumeClaim`s for session/logs, and `Deployment`.

---

## ⚙️ Configuration

Environment variables defined in `.env.example` and `bot/settings/config.py`:

| Variable | Required | Default | Description |
| --- | :---: | --- | --- |
| `API_ID` | Yes | — | Telegram API ID |
| `API_HASH` | Yes | — | Telegram API Hash |
| `BOT_TOKEN` | Yes | — | Telegram Bot Token from `@BotFather` |
| `BOT_USERNAME` | No | Fetched via `get_me()` | Bot username |
| `BOT_NAME` | No | `🎭 دوستینو` | Display name used in bot messages |
| `SESSION_NAME` | No | `/opt/<bot_id>` | Telethon session file path |
| `DEFAULT_ADMINS_USER_ID` | No | `""` | Comma-separated Telegram user IDs seeded as admins |
| `CREATOR_USER_ID` | Yes | — | Primary creator/owner Telegram user ID |
| `SUPPORT_USERNAME` | No | `DoostinoSP` | Support Telegram username (without `@`) |
| `ADS_SUPPORTER` | No | `Doostino_Ad` | Advertising support username |
| `DEFAULT_SUPPORT_CHANNEL_URL` | No | `t.me/` | Default support channel URL |
| `DEFAULT_ENTRY_PRIZE` | No | `3` | Initial coin balance for new users |
| `PROFILE_COMPLETE_BONUS` | No | `5` | Coins awarded upon completing profile |
| `DEFAULT_REFERRAL_BONUS` | No | `5` | Coins awarded per valid referral |
| `MEDIA_CHANNEL` | Yes | — | Telegram channel ID for storing profile media |
| `ANONYMOUS_MEDIAS_CHANNEL` | Yes | — | Telegram channel ID for storing anonymous messages/media |
| `REPORT_CHANNEL` | Yes | — | Telegram channel ID for receiving user abuse reports |
| `ADVANCED_SEARCH_LOG_CHANNEL` | Yes | — | Telegram channel ID for logging advanced searches |
| `REDIS_URL` | No | `127.0.0.1` (`.env.example`: `redis`) | Redis host |
| `REDIS_PORT` | No | `6379` | Redis port |
| `REDIS_PASSWOARD` | No | `None` | Redis password *(note exact key spelling in code & compose)* |
| `POSTGRES_USER` | Yes | — | PostgreSQL username |
| `POSTGRES_PASSWORD` | Yes | — | PostgreSQL password |
| `POSTGRES_DB` | Yes | — | PostgreSQL database name |
| `DB_HOST` | Yes | `db` (in `.env.example`) | PostgreSQL host |
| `DB_PORT` | Yes | `5432` | PostgreSQL port |

Additional optional tuning variables supported in `bot/settings/config.py`: `TEXT_LONG` (`3000`), `DIRECT_CHAR_MAX` (`200`), `AGE_MIN` (`13`), `AGE_MAX` (`68`), `NAME_LEN_CHAR` (`30`), `CHAT_LEN_CHAR` (`200`), `USERNAME_LIMIT_MIN` (`7`), `USERNAME_LIMIT_MAX` (`12`), `PROFILE_IMAGE_VOLUME_LIMIT` (`1024` KB), `ACC_CHAT_REQUSET_TIME_LIMIT` (`5` min), `SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT` (`10`), `SEND_GPS_HELP_URL`.

---

## 💻 Usage

### Running the Bot

```bash
cd bot
python main.py
```

On startup, `default_data()` seeds default admins, default bot configuration, and Iranian provinces/cities from `bot/settings/province_cities.json` (geocoding missing city coordinates via Nominatim), then starts the Telethon client.

### Bot Commands

| Command | Access | Description |
| --- | --- | --- |
| `/start` | Users | Start or restart the bot and open onboarding / main menu |
| `/start <code>` | Users | Open anonymous messaging for a user or register via referral |
| `/help` | Users | Show interactive help menu (plus topic subcommands `/help_*`) |
| `/rules` | Users | Display bot usage rules |
| `/silent` | Users | Configure temporary silent / Do Not Disturb mode |
| `/link` | Users | Get personal referral banner and invite link |
| `/instagram` | Users | Get anonymous link formatted for Instagram bio/stories |
| `/user_<username>` | Users | View a user's profile card |
| `/del` | Users | Reply to a chat message to delete it for both sides |
| `/del_history_<id>` | Users | Delete a conversation from recent chat history |
| `/admin` | Admins | Open the inline admin panel (users, admins, channels, broadcasts, configs) |
| `/stats` | Admins | View bot statistics (supports optional filters like `/stats 24 h` or `/stats 7 d`) |
