"""
Communication Bus - Manages all inter-agent communication.
Supports public broadcast and private channels.
"""

from typing import Dict, List, Tuple, Set
from dataclasses import dataclass, field
import logging


logger = logging.getLogger(__name__)


@dataclass
class Message:
    """Represents a message in the system."""
    sender_id: str
    content: str
    channel: str  # 'public' or channel identifier for private
    recipients: List[str] = field(default_factory=list)
    round_num: int = 0

    def to_dict(self) -> Dict:
        """Convert to dictionary for logging."""
        return {
            "sender": self.sender_id,
            "content": self.content,
            "channel": self.channel,
            "recipients": self.recipients,
            "round": self.round_num
        }


class CommunicationBus:
    """
    Manages all inter-agent communication.
    Supports public broadcast and private channels between agents.
    """

    def __init__(self):
        """Initialize communication bus."""
        self.public_channel: List[Message] = []
        self.private_channels: Dict[Tuple[str, ...], List[Message]] = {}
        self._agent_last_read: Dict[str, int] = {}  # Track what each agent has read

    def broadcast(self, sender_id: str, content: str, round_num: int) -> Message:
        """
        Send a message to the public channel.

        Args:
            sender_id: ID of sending agent
            content: Message content
            round_num: Current round number

        Returns:
            Message object that was sent
        """
        message = Message(
            sender_id=sender_id,
            content=content,
            channel="public",
            round_num=round_num
        )
        self.public_channel.append(message)
        logger.debug(f"Public message from {sender_id}: {content[:50]}...")
        return message

    def send_private(
        self,
        sender_id: str,
        recipient_ids: List[str],
        content: str,
        round_num: int
    ) -> Message:
        """
        Send a private message to specific agents.

        Args:
            sender_id: ID of sending agent
            recipient_ids: List of recipient agent IDs
            content: Message content
            round_num: Current round number

        Returns:
            Message object that was sent
        """
        # Create sorted channel key for consistency
        participants = tuple(sorted([sender_id] + recipient_ids))
        channel_key = participants

        if channel_key not in self.private_channels:
            self.private_channels[channel_key] = []

        message = Message(
            sender_id=sender_id,
            content=content,
            channel=f"private_{'-'.join(participants)}",
            recipients=recipient_ids,
            round_num=round_num
        )
        self.private_channels[channel_key].append(message)
        logger.debug(f"Private message from {sender_id} to {recipient_ids}: {content[:50]}...")
        return message

    def get_messages_for(self, agent_id: str, round_num: int) -> List[Message]:
        """
        Get all new messages for a specific agent.

        Args:
            agent_id: ID of the agent
            round_num: Current round number

        Returns:
            List of new messages (public + private addressed to this agent)
        """
        messages = []

        # Get last read position for this agent
        last_read_idx = self._agent_last_read.get(agent_id, 0)

        # Get new public messages
        new_public = self.public_channel[last_read_idx:]
        messages.extend([msg for msg in new_public if msg.sender_id != agent_id])

        # Get private messages where this agent is a participant
        for channel_key, channel_messages in self.private_channels.items():
            if agent_id in channel_key:
                # Get messages from this channel for current round
                for msg in channel_messages:
                    if msg.round_num == round_num and msg.sender_id != agent_id:
                        messages.append(msg)

        # Update last read position
        self._agent_last_read[agent_id] = len(self.public_channel)

        return messages

    def get_all_public_messages(self) -> List[Message]:
        """Get all public messages."""
        return self.public_channel.copy()

    def get_all_private_messages(self) -> Dict[Tuple[str, ...], List[Message]]:
        """Get all private channel messages."""
        return {k: v.copy() for k, v in self.private_channels.items()}

    def get_private_channel(self, participants: List[str]) -> List[Message]:
        """
        Get messages from a specific private channel.

        Args:
            participants: List of agent IDs in the channel

        Returns:
            List of messages in that channel
        """
        channel_key = tuple(sorted(participants))
        return self.private_channels.get(channel_key, []).copy()

    def to_dict(self) -> Dict:
        """Serialize to dictionary for logging."""
        return {
            "public_messages": [msg.to_dict() for msg in self.public_channel],
            "private_channels": {
                "-".join(k): [msg.to_dict() for msg in v]
                for k, v in self.private_channels.items()
            }
        }