"""Cassandra database connection management.

This module provides a configured Cassandra session for database operations
with the metadata keyspace.
"""

from cassandra.cluster import Cluster, ExecutionProfile, EXEC_PROFILE_DEFAULT
from cassandra.policies import DCAwareRoundRobinPolicy, RetryPolicy
from config import settings

_session = None


def get_cassandra_session():
    """Return the shared Cassandra session, creating it once on first call."""
    global _session
    if _session is None:
        execution_profile = ExecutionProfile(
            load_balancing_policy=DCAwareRoundRobinPolicy(local_dc='datacenter1'),
            request_timeout=60.0,
            retry_policy=RetryPolicy()
        )
        cluster = Cluster(
            [settings.cassandra_contact_points], port=settings.cassandra_port,
            protocol_version=5, execution_profiles={EXEC_PROFILE_DEFAULT: execution_profile}
        )
        _session = cluster.connect('metadata')
    return _session
