
# 🕌 Quran Ultimate Pro

An advanced Telegram bot for reading, exploring, and studying the Holy Quran.

## ✨ Features

- 📖 Quran reading (114 Surahs)
- 🔎 Search Quranic verses
- 🌍 Persian translation
- 🎧 Mishary Alafasy audio recitation
- 📚 Quran Tafsir
- ✨ Daily Quran verse
- 🔖 Bookmarks
- 📊 Reading progress
- 👑 Owner control panel
- ⚡ Request rate limiting
- 🛡️ Error handling and logging

## 🛠️ Technology

- Python 3.12
- Aiogram 3
- aiohttp
- Telegram Bot API
- GitHub Actions
- Temporary in-memory storage

## 🔐 Security

- Bot credentials are stored in GitHub Secrets.
- No bot token is stored in source code.
- No permanent user database is used.
- User data is stored temporarily in RAM.
- User data is cleared when the bot process restarts.
- Sensitive environment files are excluded using `.gitignore`.

## ⚙️ GitHub Setup

### 1. Create a Telegram Bot

Create a bot using [@BotFather](https://t.me/BotFather).

Keep your bot token private.

### 2. Configure GitHub Secrets

Open:

Repository → Settings → Secrets and variables → Actions

Create these repository secrets:

| Secret | Description |
|---|---|
| `BOT_TOKEN` | Telegram bot token |
| `OWNER_ID` | Telegram numeric owner ID |

Never publish these values.

### 3. Enable GitHub Actions

Open the Actions tab and enable workflows if necessary.

The bot can be started manually using:

`Quran Ultimate Pro → Run workflow`

It is also scheduled to run every six hours.

## 🚀 Dependencies

Install dependencies with:

```bash
python -m pip install -r requirements.txt
```

## ▶️ Run Locally

Set the environment variables:

```bash
BOT_TOKEN=your_bot_token
OWNER_ID=your_telegram_id
```

Then run:

```bash
python main.py
```

Never put real credentials in source code or commit them to GitHub.

## ⚠️ Storage and Runtime Limitations

- User information is stored only in process memory.
- Bookmarks and reading progress are temporary.
- Restarting the bot clears all in-memory user data.
- GitHub Actions does not guarantee uninterrupted 24/7 operation.
- Scheduled workflows may experience delays.
- Each workflow execution has a limited runtime.

## 📜 Quran Text Source

Quran text is provided through the Tanzil Quran text project.

Please preserve the original attribution and copyright notice included with the Quran data file.

## 📄 License

Project source code licensing and third-party content licensing must be considered separately.

---

**Quran Ultimate Pro**  
A Quran study and reading project powered by Python and Telegram.
