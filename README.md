# notifier

A systemd-backed Python service that monitors system journal events (e.g. SSH connections) and forwards notifications to messaging platforms such as Discord and Telegram.

## Overview

`notifier` is a lightweight Python monitoring daemon for Linux. It monitors the systemd journal in real time for `sshd` syslog messages, parses SSH authentication and session events, and dispatches formatted messages to configured chat platforms (Discord and Telegram).

The service runs as a `systemd` unit, is configured via `/etc/notifier/.env`, and uses only the Python standard library (no external runtime dependencies).

## Features

- **Journal monitoring** — Follows the systemd journal in real time for `sshd` syslog messages.
- **SSH event detection** — Detects and parses accepted connections, closed connections, session closures, and disconnect events.
- **Discord notifications** — Sends formatted messages to a Discord channel via the Discord REST API (bot token).
- **Telegram notifications** — Sends formatted messages to a Telegram chat via the Telegram Bot API.
- **Extensible architecture** — Pluggable service registry, message dispatchers, and monitor loaders.
- **systemd integration** — Installs as a system service with auto-restart and boot-time startup.
- **Environment-driven configuration** — All settings controlled via `/etc/notifier/.env`.

## Project Structure

```
new_notifier/
├── README.md
├── install.sh              # Installation script
├── uninstall.sh            # Uninstallation script
├── requirements.txt        # Python dependencies (stdlib only)
├── .gitignore
├── app/                    # Python application source
│   ├── app.py              # Main entry point
│   ├── api/                # API clients
│   │   ├── discord/        # Discord API client and credentials
│   │   └── telegram/       # Telegram API client and credentials
│   ├── core/               # Config, messages, services framework
│   ├── messaging/          # Messaging service and dispatchers
│   └── monitor/            # Monitor service and journal monitors
└── service/                # systemd unit and environment files
    ├── notifier.service
    └── notifier.env.example
```

## Configuration

### Environment variables (`/etc/notifier/.env`)

The installer (`install.sh`) automatically copies `service/notifier.env.example` to `/etc/notifier/.env` (if it doesn't already exist) during installation. The path is derived from `SERVICE_NAME=notifier`, `ENV_DIR="/etc/${SERVICE_NAME}"`, `ENV_FILE="${ENV_DIR}/.env"` as shown in the install script. After installation, edit `/etc/notifier/.env` directly with your settings:

| Variable | Description | Required | Example |
|---|---|---|---|
| `TELEGRAM_BOT_TOKEN` | Telegram bot token | No (for Telegram) | `123456:ABC-DEF1234...` |
| `TELEGRAM_CHAT_ID` | Telegram chat ID to send messages to | No (for Telegram) | `-1001234567890` |
| `DISCORD_BOT_TOKEN` | Discord bot token | No (for Discord) | `MTIz...` |
| `DISCORD_CHANNEL_ID` | Discord channel ID to send messages to | No (for Discord) | `123456789012345678` |
| `LOG_LEVEL` | Logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`) | No | `INFO` |

### Discord bot setup

1. Create a bot application at the [Discord Developer Portal](https://discord.com/developers/applications).
2. Add a bot to the application and copy its token.
3. Invite the bot to your server with the `bot` scope.
4. Enable the **Message Content Intent** in the bot settings.
5. Copy the target channel ID (enable Developer Mode in Discord, right-click the channel → Copy Channel ID).
6. Edit `/etc/notifier/.env` and set `DISCORD_BOT_TOKEN` and `DISCORD_CHANNEL_ID`.

### Telegram bot setup

1. Create a bot via [@BotFather](https://t.me/botfather) on Telegram and copy its token.
2. Start a chat with your bot and obtain the chat ID (e.g. via `https://api.telegram.org/bot<TOKEN>/getUpdates`).
3. Edit `/etc/notifier/.env` and set `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`.

## Message Flow

### Message storage

Messages are held in an in-memory queue (`MessageStore`) shared between services:

- **`queue(message)`** — Appends a `Message` (with `message_type` and `html` fields) to the queue.
- **`dequeue()`** — Pops and returns the oldest message, or `None` if the queue is empty.

Monitors (e.g. `SSHMonitor`) detect events in the journal and call `MessageStore.queue(Message(...))` to enqueue a formatted HTML message.

### Message dispatching

`MessagingModule` is responsible for delivering queued messages to chat platforms:

1. On start, it discovers all message dispatcher classes (e.g. `DiscordMessageDispatcher`, `TelegramMessageDispatcher`) via `MessageDispatcherDiscovery` and calls `initialize()` on each.
2. It then runs a dispatch loop that calls `MessageStore.dequeue()` every 5 seconds.
3. Each dequeued message is dispatched to every initialized dispatcher.
4. Dispatchers convert the HTML payload to platform-specific formatting and send it (e.g. `DiscordMessageDispatcher` sends via the Discord REST API).

This decouples event detection (monitors) from message delivery (dispatchers), allowing new monitors and messaging platforms to be added independently.


## Installation

The project includes an `install.sh` script that handles the full setup:

```bash
cd /path/to/notifier
sudo ./install.sh
```

What `install.sh` does:

1. Prompts for confirmation before proceeding.
2. Creates `/opt/notifier` and copies the application files there.
3. Creates a Python virtual environment at `/opt/notifier/.venv`.
4. Installs Python dependencies from `requirements.txt` (currently none — standard library only).
5. Creates `/etc/notifier/` and copies `service/notifier.env.example` to `/etc/notifier/.env` (if it doesn't already exist).
6. Installs `service/notifier.service` to `/etc/systemd/system/notifier.service`.
7. Reloads systemd, enables and starts the `notifier` service.

### Manual installation

If you prefer to install manually:

```bash
# Create application directory
sudo mkdir -p /opt/notifier
sudo cp -r app /opt/notifier/
sudo chown -R $(id -un):$(id -gn) /opt/notifier

# Create virtual environment and install dependencies
python3 -m venv /opt/notifier/.venv
/opt/notifier/.venv/bin/pip install -r requirements.txt

# Create config directory and environment file
sudo mkdir -p /etc/notifier
sudo install -m 600 service/notifier.env.example /etc/notifier/.env
# Edit /etc/notifier/.env with your credentials

# Install systemd service
sudo install -m 644 service/notifier.service /etc/systemd/system/notifier.service
sudo systemctl daemon-reload
sudo systemctl enable --now notifier
```

## Usage

### Service management

```bash
# Check service status
sudo systemctl status notifier

# View live logs
sudo journalctl -u notifier -f

# Restart the service
sudo systemctl restart notifier

# Stop the service
sudo systemctl stop notifier
```

### Log output

The service logs to stdout, which systemd captures into the journal. Example log lines:

```
2024-01-15 08:30:00 [notifier] [INFO] Starting services...
2024-01-15 08:30:01 [notifier] [INFO] Starting service 'monitoring'.
2024-01-15 08:30:01 [notifier] [INFO] Discovered 1 monitors.
2024-01-15 08:30:01 [notifier] [INFO] Starting monitor: SSHMonitor
2024-01-15 08:30:01 [notifier] [INFO] Service 'monitoring' started successfully.
2024-01-15 08:30:02 [notifier] [INFO] Starting service 'messaging'.
2024-01-15 08:30:02 [notifier] [INFO] Service 'messaging' started successfully.
2024-01-15 08:30:02 [notifier] [INFO] Started 2/2 services.
```

When an SSH connection is detected, a message like the following is dispatched to Discord:

```
🟢 **SSH Connection Established**
Method: `password`
Source: `192.168.1.100:54321`
```

## Uninstallation

```bash
sudo ./uninstall.sh
```

The uninstaller stops and disables the systemd service, removes the unit file, deletes `/opt/notifier`, and optionally removes `/etc/notifier/`.

## Development

### Adding a new message dispatcher

1. Create a class that inherits from `MessageDispatcherBase` (`app/messaging/models/base/message_dispatcher_base.py`).
2. Implement `initialize()` and `dispatch(htmlPayload)`.
3. Place it in `app/messaging/dispatchers/`.
4. The `MessageDispatcherDiscovery` class will automatically discover it via `pkgutil` at runtime.

### Adding a new monitor

1. Create a class that inherits from `MonitorBase` (or `JournalMonitorBase` for journal-based monitors).
2. Implement `monitor()`, `available()`, and optionally `_on_event()`.
3. For journal monitors, use `JournalMonitorLoader` to load your monitor class.
4. The `MonitorDiscovery` class will automatically discover it at runtime.

## Requirements

- Python 3.8+
- Linux with `systemd` and `journalctl`
- `sudo` access for installation
- A Discord bot token and channel ID (for Discord notifications)
- A Telegram bot token and chat ID (for Telegram notifications)