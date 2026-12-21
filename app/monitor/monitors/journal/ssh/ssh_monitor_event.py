

from enum import Enum

class SSH_MONITOR_EVENT(Enum):
    connection_accepted = "ssh.connection.accepted"
    connection_disconnected = "ssh.connection.disconnected"
    connection_closed = "ssh.connection.closed"
    session_closed = "ssh.session.closed"
    