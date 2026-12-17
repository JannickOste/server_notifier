import asyncio
import json
from typing import Dict, Optional
import urllib.error
import urllib.request


class DiscordAPI:

    BASE_URL = "https://discord.com/api/v10"
    TIMEOUT = 15

    @staticmethod
    def __request(token: str, method: str, endpoint: str, payload: Optional[Dict] = None) -> dict:
        data = None

        if payload is not None:
            data = json.dumps(payload).encode("utf-8")

        request = urllib.request.Request(
            f"{DiscordAPI.BASE_URL}/{endpoint.lstrip('/')}",
            data=data,
            headers={
                "Authorization": f"Bot {token}",
                "Content-Type": "application/json",
                "User-Agent": "DiscordBot (notifier, 1.0.0)",
            },
            method=method,
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=DiscordAPI.TIMEOUT,
            ) as response:
                body = response.read().decode("utf-8")
                return json.loads(body) if body else {}

        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(
                f"Discord HTTP {exc.code}: {body}"
            ) from exc

    @staticmethod
    async def get_current_bot(token: str) -> dict:
        return await asyncio.to_thread(
            DiscordAPI.__request,
            token,
            "GET",
            "/users/@me",
        )

    @staticmethod
    async def get_channel(token: str, channel_id: str) -> dict:
        return await asyncio.to_thread(
            DiscordAPI.__request,
            token,
            "GET",
            f"/channels/{channel_id}",
        )

    @staticmethod
    async def send_message(token: str, channel_id: str, content: str) -> dict:
        return await asyncio.to_thread(
            DiscordAPI.__request,
            token,
            "POST",
            f"/channels/{channel_id}/messages",
            {"content": content},
        )