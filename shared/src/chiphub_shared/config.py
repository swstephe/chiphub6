import os
from pathlib import Path


def is_running_in_container() -> bool:
    # 1. Check for Docker or Podman marker files
    if Path("/.dockerenv").exists() or Path("/run/.containerenv").exists():
        return True

    # 2. Check Linux control groups (cgroups) for container runtimes
    cgroup_path = Path("/proc/1/cgroup")
    if cgroup_path.exists():
        try:
            content = cgroup_path.read_text()
            keywords = ("docker", "kubepods", "containerd", "podman", "lxc")
            if any(keyword in content for keyword in keywords):
                return True
        except OSError:
            pass

    # 3. Check for Kubenetes service environment variables
    if "KUBERNETES_SERVICE_HOST" in os.environ:
        return True

    return False


IN_CONTAINER = is_running_in_container()
POSTGRES_USER = os.environ.get("POSTGRES_USER", "chiphub")
POSTGRES_PASSWORD = os.environ.get("POSTGRES_PASSWORD", "chiphub")
POSTGRES_HOST = os.environ.get("POSTGRES_HOST", "postgres" if IN_CONTAINER else "localhost")
POSTGRES_PORT = os.environ.get("POSTGRES_PORT", "5432" if IN_CONTAINER else "5433")
POSTGRES_DB = os.environ.get("POSTGRES_DB", "chiphub")
POSTGRES_URL = os.environ.get("POSTGRES_URL")
if POSTGRES_URL is None:
    POSTGRES_URL = "postgresql://"
    if POSTGRES_USER:
        POSTGRES_URL += POSTGRES_USER
        if POSTGRES_PASSWORD:
            POSTGRES_URL += ":" + POSTGRES_PASSWORD
        POSTGRES_URL += "@"
    if POSTGRES_HOST:
        POSTGRES_URL += POSTGRES_HOST
    if POSTGRES_PORT:
        POSTGRES_URL += ":" + POSTGRES_PORT
    if POSTGRES_DB:
        POSTGRES_URL += "/" + POSTGRES_DB
REDIS_HOST = os.environ.get("REDIS_HOST", "redis" if IN_CONTAINER else "localhost")
REDIS_PORT = os.environ.get("REDIS_PORT", "6379" if IN_CONTAINER else "6380")
REDIS_DB = os.environ.get("REDIS_DB", "0")
REDIS_URL = os.environ.get("REDIS_URL")
if REDIS_URL is None:
    REDIS_URL = "redis://"
    if REDIS_HOST:
        REDIS_URL += REDIS_HOST
    if REDIS_PORT:
        REDIS_URL += ":" + REDIS_PORT
    if REDIS_DB:
        REDIS_URL += "/" + REDIS_DB
