"""Unit tests for Communication Bus."""

import pytest
from src.crex.communication.bus import CommunicationBus, Message


def test_communication_bus_initialization():
    """Test communication bus initialization."""
    bus = CommunicationBus()

    assert len(bus.public_channel) == 0
    assert len(bus.private_channels) == 0


def test_broadcast_message():
    """Test broadcasting a public message."""
    bus = CommunicationBus()

    msg = bus.broadcast("Agent_A", "Hello everyone", round_num=1)

    assert isinstance(msg, Message)
    assert msg.sender_id == "Agent_A"
    assert msg.content == "Hello everyone"
    assert msg.channel == "public"
    assert len(bus.public_channel) == 1


def test_send_private_message():
    """Test sending a private message."""
    bus = CommunicationBus()

    msg = bus.send_private(
        "Agent_A",
        ["Agent_B"],
        "Secret message",
        round_num=1
    )

    assert isinstance(msg, Message)
    assert msg.sender_id == "Agent_A"
    assert "Agent_B" in msg.recipients
    assert "private" in msg.channel
    assert len(bus.private_channels) == 1


def test_get_messages_for_agent():
    """Test getting messages for a specific agent."""
    bus = CommunicationBus()

    # Send some messages
    bus.broadcast("Agent_A", "Public message 1", round_num=1)
    bus.broadcast("Agent_B", "Public message 2", round_num=1)
    bus.send_private("Agent_A", ["Agent_B"], "Private to B", round_num=1)

    # Get messages for Agent_B
    messages = bus.get_messages_for("Agent_B", round_num=1)

    # Should get 1 public message (not from self) + 1 private message
    public_msgs = [m for m in messages if m.channel == "public"]
    private_msgs = [m for m in messages if "private" in m.channel]

    assert len(public_msgs) == 1  # Only Agent_A's public message
    assert len(private_msgs) == 1


def test_private_channel_bidirectional():
    """Test that private channel is bidirectional."""
    bus = CommunicationBus()

    bus.send_private("Agent_A", ["Agent_B"], "A to B", round_num=1)
    bus.send_private("Agent_B", ["Agent_A"], "B to A", round_num=1)

    # Should be in same channel
    assert len(bus.private_channels) == 1

    channel_key = tuple(sorted(["Agent_A", "Agent_B"]))
    channel_messages = bus.private_channels[channel_key]
    assert len(channel_messages) == 2


def test_get_all_public_messages():
    """Test getting all public messages."""
    bus = CommunicationBus()

    bus.broadcast("Agent_A", "Message 1", round_num=1)
    bus.broadcast("Agent_B", "Message 2", round_num=1)

    all_public = bus.get_all_public_messages()
    assert len(all_public) == 2


def test_get_private_channel():
    """Test getting specific private channel."""
    bus = CommunicationBus()

    bus.send_private("Agent_A", ["Agent_B"], "Secret 1", round_num=1)
    bus.send_private("Agent_A", ["Agent_C"], "Secret 2", round_num=1)

    channel_ab = bus.get_private_channel(["Agent_A", "Agent_B"])
    channel_ac = bus.get_private_channel(["Agent_A", "Agent_C"])

    assert len(channel_ab) == 1
    assert len(channel_ac) == 1
    assert channel_ab[0].content == "Secret 1"
    assert channel_ac[0].content == "Secret 2"


def test_message_to_dict():
    """Test message serialization."""
    msg = Message(
        sender_id="Agent_A",
        content="Test",
        channel="public",
        recipients=[],
        round_num=1
    )

    msg_dict = msg.to_dict()
    assert msg_dict["sender"] == "Agent_A"
    assert msg_dict["content"] == "Test"
    assert msg_dict["channel"] == "public"
    assert msg_dict["round"] == 1