import asyncio
import json
from typing import Any, Dict, Optional
import urllib.error
import urllib.request


class TelegramAPI:
    BASE_URL = "https://api.telegram.org"
    TIMEOUT = 15

    @staticmethod
    def __request(
        token: str,
        method: str,
        endpoint: str,
        payload: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        data = None

        if payload is not None:
            data = json.dumps(payload).encode("utf-8")

        request = urllib.request.Request(
            f"{TelegramAPI.BASE_URL}/bot{token}/{endpoint.lstrip('/')}",
            data=data,
            headers={
                "Content-Type": "application/json",
                "User-Agent": "Notifier/1.0.0",
            },
            method=method,
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=TelegramAPI.TIMEOUT,
            ) as response:

                body = response.read().decode("utf-8")
                result = json.loads(body) if body else {}

                if not result.get("ok"):
                    raise RuntimeError(
                        f"Telegram API error: {result}"
                    )

                return result.get("result", {})

        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")

            raise RuntimeError(
                f"Telegram HTTP {exc.code}: {body}"
            ) from exc

    @staticmethod
    async def get_current_bot(token: str) -> Dict[str, Any]:
        return await asyncio.to_thread(
            TelegramAPI.__request,
            token,
            "GET",
            "getMe",
        )

    @staticmethod
    async def get_chat(token: str, chat_id: str) -> Dict[str, Any]:
        return await asyncio.to_thread(
            TelegramAPI.__request,
            token,
            "POST",
            "getChat",
            {"chat_id": chat_id},
        )

    @staticmethod
    async def send_message(
        token: str,
        chat_id: str,
        content: str,
    ) -> Dict[str, Any]:
        return await asyncio.to_thread(
            TelegramAPI.__request,
            token,
            "POST",
            "sendMessage",
            {
                "chat_id": chat_id,
                "text": content,
                "parse_mode": "HTML",
                "link_preview_options": {
                    "is_disabled": True,
                },
            },
        )