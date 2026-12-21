
from dataclasses import dataclass
import html
from app.core.messages.message import Message


class SSHConnectionMessage(Message):
    message_type: str = "ssh.connection.accepted"  
    
    @staticmethod
    def create(
        hostname: str,
        method: str,
        source: str,
        port: str
    ) -> "SSHConnectionMessage":
        return SSHConnectionMessage(
            html=(
                    "🟢 <b>SSH Connection Established</b>\n"
                    f"Hostname: <code>{html.escape(hostname)}</code>\n"
                    f"Method: <code>{html.escape(method)}</code>\n"
                    f"Source: <code>{html.escape(source)}:{html.escape(port)}</code>"
            ),
            message_type=SSHConnectionMessage.message_type,
        )

