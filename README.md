<h1 align="center">🤖 Doostino | دوستینو</h1>

<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-blue.svg" />
  <img src="https://img.shields.io/badge/python-3.11+-green.svg" />
  <img src="https://img.shields.io/badge/database-postgresql-orange" />
  <img src="https://img.shields.io/badge/cache-redis-red" />
  <img src="https://img.shields.io/badge/telegram-telethon-blue" />
  <img src="https://img.shields.io/badge/license-MIT-purple" />
</p>

---

<p align="center">
  <img src="https://cdn-icons-png.flaticon.com/512/210/210545.png" width="120" alt="Dustino logo" />
</p>

---

## 🌐 English

**Dustino** is a powerful anonymous chat bot built for Telegram using Python & Telethon. It enables **private matchmaking**, **smart search**, **social interaction**, and **real-time messaging** — all backed by PostgreSQL & Redis.


---

## ✨ Core Features

| 💡 Feature                  | ✅ Description |
|----------------------------|----------------|
| 🔎 Advanced Search         | Search by gender, age, location, province, new users, users without chat |
| 📍 Location-aware Matching | Match nearby users with location support |
| 🧑‍🤝‍🧑 Anonymous Matchmaking  | Gender-based matching with filters |
| 🔐 Protected Messaging      | Messages can’t be copied, forwarded, or saved |
| 💬 Real Chat Interface     | Reply to messages, send reactions for a natural UX |
| ❌ Message Deletion        | Delete messages from user’s inbox remotely |
| 💌 Direct Messaging        | Private DMs outside anonymous sessions |
| 🎁 Send Gifts              | Fun, themed virtual gifts for users |
| 🔔 Notifications           | Get notified when someone becomes available |
| 📥 Chat Requests           | Request chats instead of auto-matching |
| 👍 Likes & 👎 Dislikes       | Rate matched users and profiles |
| ➕ Follow / ➖ Unfollow      | Keep track of favorite users |
| 🚫 Block / 🔓 Unblock       | Control your boundaries |
| 🛠️ Admin Panel             | Powerful tools: config management, broadcast, staff control |
| 📊 Channel Integration     | Forward users, show bot stats in channels |

---

## 🧰 Tech Stack

- **Language:** Python 3.11+
- **Framework:** Telethon (Telegram MTProto client)
- **Database:** PostgreSQL (SQLAlchemy ORM)
- **Cache/Session Store:** Redis + Redis OM (JSON caching)
- **Async Engine:** asyncio

---

## 🚀 Quick Start

### 🔧 Prerequisites

```bash
# Required services
# install and setup (Redis/PostgreSQL)
# Python environment
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
