# 📊 YT-Vantage Bot

YT-Vantage is an asynchronous Telegram Bot built with Python that helps users instantly compare the performance of their favorite YouTube channels. Whether you want to see who got more views on their latest VODs or whose Shorts are currently trending, YT-Vantage provides a quick, visual, and data-driven answer.

## ✨ Features

- **Instant Channel Comparisons:** Compare two or more YouTube channels side-by-side using the `/compare` command.
- **VODs & Shorts Support:** Toggle seamlessly between Long-Form videos (VODs) and YouTube Shorts directly in the chat using interactive inline buttons.
- **Visual Analytics:** Automatically generates and sends a beautiful, dark-themed Bar Chart comparing the views of the top videos for the requested channels.
- **Smart Caching System:** Integrates a local SQLite database (`aiosqlite`) to cache channel IDs and video statistics, minimizing YouTube API quota usage and speeding up response times. Background tasks automatically prune stale cache data.
- **Resilient API Handling:** Built-in asynchronous retry mechanisms with exponential backoff to handle transient YouTube API errors gracefully.
- **Dockerized Deployments:** Fully containerized with `Dockerfile` and `docker-compose.yml` for effortless, isolated deployment across any environment.

## 🛠️ Technology Stack

- **[Python 3.10+](https://www.python.org/):** Core programming language.
- **[Aiogram 3.x](https://aiogram.dev/):** Modern and fully asynchronous framework for Telegram Bot API.
- **[Google API Python Client](https://github.com/googleapis/google-api-python-client):** Official library to interact with the YouTube Data API v3.
- **[AioSQLite](https://aiosqlite.omnilib.dev/en/stable/):** Asynchronous SQLite library for managing local caching and state without blocking the async event loop.
- **[Matplotlib](https://matplotlib.org/):** Used for generating the on-the-fly comparison bar charts.
- **[Docker & Docker Compose](https://www.docker.com/):** For containerization and environment consistency.

## 🚀 Getting Started

### Prerequisites

You need to have **Docker** and **Docker Compose** installed on your machine.

1. Clone or download the repository.
2. Ensure you have the keys configured directly in the deployment.
3. Run the application using Docker Compose:
   ```bash
   docker compose up -d --build
   ```

## 💻 Usage

Start a chat with your bot on Telegram and type:

```
/compare [Channel1] [Channel2]
```

_Example:_ `/compare PewDiePie "MrBeast Gaming"` (Use quotes for channel names with spaces).

The bot will return a detailed report of their top 3 performing videos and a comparison chart, with a button to easily switch between tracking their VODs or Shorts.
