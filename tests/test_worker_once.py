import pytest
from unittest.mock import Mock
import worker_once


def test_requires_redis(monkeypatch):
    monkeypatch.delenv("REDIS_URL", raising=False)
    with pytest.raises(SystemExit):
        worker_once.main()


@pytest.mark.parametrize("errors,expected", [(0, 0), (2, 1)])
def test_batch(monkeypatch, errors, expected):
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    client = Mock()
    lease = Mock()
    run = Mock(return_value={"processed": 2, "errors": errors})
    monkeypatch.setattr(worker_once, "redis_client_from_url", Mock(return_value=client))
    monkeypatch.setattr(worker_once, "RedisLease", Mock(return_value=lease))
    monkeypatch.setattr(worker_once, "run_once", run)
    assert worker_once.main() == expected
    client.ping.assert_called_once()
    run.assert_called_once_with(lease)
    client.close.assert_called_once()


def test_redis_failure_closes_client(monkeypatch):
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    client = Mock()
    client.ping.side_effect = RuntimeError("unavailable")
    run = Mock()
    monkeypatch.setattr(worker_once, "redis_client_from_url", Mock(return_value=client))
    monkeypatch.setattr(worker_once, "run_once", run)
    with pytest.raises(RuntimeError):
        worker_once.main()
    run.assert_not_called()
    client.close.assert_called_once()
