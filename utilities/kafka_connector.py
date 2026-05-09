"""Kafka connection management.

This module provides functions to create Kafka admin clients and producers
for message streaming operations, with optional SASL authentication.
Uses singletons to avoid creating new connections per request.
"""

from confluent_kafka import Producer
from confluent_kafka.admin import AdminClient

from config import settings

_admin_client = None
_producer = None

KAFKA_PRODUCER_BUFFER_SIZE = 200000


def _apply_sasl_config(config):
    """Add SASL authentication keys to a Kafka config dict if credentials are set."""
    kafka_username = getattr(settings, "kafka_username", "")
    if kafka_username:
        config["security.protocol"] = getattr(
            settings, "kafka_security_protocol", "SASL_PLAINTEXT"
        )
        config["sasl.mechanism"] = getattr(
            settings, "kafka_sasl_mechanism", "PLAIN"
        )
        config["sasl.username"] = kafka_username
        config["sasl.password"] = getattr(settings, "kafka_password", "")
    return config


def get_kafka_admin_client():
    """Return a singleton Kafka admin client with optional SASL.

    Returns:
        Configured Kafka AdminClient instance.
    """
    global _admin_client
    if _admin_client is None:
        config = {"bootstrap.servers": settings.kafka_brokers}
        _apply_sasl_config(config)
        _admin_client = AdminClient(config)
    return _admin_client


def get_kafka_producer():
    """Return a singleton Kafka producer with optional SASL.

    Returns:
        Configured Kafka Producer instance.
    """
    global _producer
    if _producer is None:
        config = {
            "bootstrap.servers": settings.kafka_brokers,
            "queue.buffering.max.messages": KAFKA_PRODUCER_BUFFER_SIZE,
        }
        _apply_sasl_config(config)
        _producer = Producer(config)
    return _producer
