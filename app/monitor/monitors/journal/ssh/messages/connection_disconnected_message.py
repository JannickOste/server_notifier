
from dataclasses import dataclass
import html
from app.core.messages.message import Message


class SSHConnectionDisconnectedMessage(Message):
    message_type: str = "ssh.connection.closed"  
    
    @staticmethod
    def create(
        hostname: str,
        source: str,
        reason: str
    ) -> "SSHConnectionDisconnectedMessage":
        return SSHConnectionDisconnectedMessage(
                message_type="ssh.connection.disconnected",
                html=(
                    "🟡 <b>SSH Connection disconnected</b>\n"
                    f"Hostname: <code>{html.escape(hostname)}</code>\n"
                    f"IP: <code>{html.escape(source)}</code>\n"
                    f"Reason: <code>{html.escape(reason)}</code>"
                ),
            )