
from dataclasses import dataclass
import html
from app.core.messages.message import Message


class SSHConnectionClosedMessage(Message):
    message_type: str = "ssh.connection.closed"  
    
    @staticmethod
    def create(
        hostname: str,
        user: str,
        source: str,
        port: str
    ) -> "SSHConnectionClosedMessage":
        return SSHConnectionClosedMessage(
            html=(
                    "🔴 <b>SSH Connection closed</b>\n"
                    f"Hostname: <code>{html.escape(hostname)}</code>\n"
                    f"User: <code>{html.escape(user)}</code>\n"
                    f"Source: <code>{html.escape(source)}:{html.escape(port)}</code>"
            ),
            message_type=SSHConnectionClosedMessage.message_type,
        )

