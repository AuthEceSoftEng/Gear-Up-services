import docker
from docker.errors import DockerException
from fastapi import HTTPException


def get_docker_client_or_503():
    try:
        docker_client = docker.from_env()
        docker_client.ping()
        return docker_client
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail=(
                "Docker is not available. Ensure Docker Engine is running and "
                "the Docker socket is accessible (e.g. /var/run/docker.sock)."
            ),
        ) from exc
    except DockerException as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Docker is unavailable: {str(exc)}",
        ) from exc