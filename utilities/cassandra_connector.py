"""Cassandra database connection management.

This module provides a configured Cassandra session for database operations
with the metadata keyspace.
"""

from cassandra.cluster import Cluster, ExecutionProfile, EXEC_PROFILE_DEFAULT
from cassandra.policies import DCAwareRoundRobinPolicy, RetryPolicy
from config import settings


def get_cassandra_session():
    """Create and return a configured Cassandra database session.
    
    Returns:
        Configured Cassandra session connected to the metadata keyspace.
    """
    # Replace with your actual datacenter name
    execution_profile = ExecutionProfile(
        load_balancing_policy=DCAwareRoundRobinPolicy(local_dc='datacenter1'),
        request_timeout=60.0,  # Increase the timeout to 60 seconds
        retry_policy=RetryPolicy()  # Optional: Retry policy for failed requests
    )

    cluster = Cluster(
        [settings.cassandra_contact_points], port=settings.cassandra_port,
        protocol_version=5, execution_profiles={EXEC_PROFILE_DEFAULT: execution_profile}
    )
    # Make sure the keyspace is set correctly
    session = cluster.connect('metadata')
    return session
