"""Run one calendar retry batch; suitable for a scheduled external process."""
import json
import os

from infra import RedisLease, redis_client_from_url
from worker import run_once


def main() -> int:
    url = os.environ.get("REDIS_URL", "").strip()
    if not url:
        raise SystemExit("REDIS_URL is required")
    client = redis_client_from_url(url)
    try:
        client.ping()
        result = run_once(RedisLease(client))
        print(json.dumps(result, sort_keys=True))
        return 1 if result.get("errors", 0) else 0
    finally:
        client.close()


if __name__ == "__main__":
    raise SystemExit(main())
