import json

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.models import Organization
from app.models.base import Base
import mcp_app.server as mcp_server


@pytest.fixture()
def mcp_db(monkeypatch):
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    Base.metadata.create_all(engine)
    with testing_session() as db:
        db.add(Organization(id=1, name="MCP Clinic", slug="mcp-clinic", timezone="Europe/Berlin"))
        db.commit()
    monkeypatch.setattr(mcp_server, "SessionLocal", testing_session)
    yield testing_session
    engine.dispose()


def test_notification_delivery_health_resource_returns_aggregate_counts(mcp_db):
    raw = mcp_server.notification_delivery_health_resource()
    data = json.loads(raw)
    assert set(data.keys()) == {
        "pending",
        "sending",
        "delivered",
        "failed",
        "suppressed",
        "not_configured",
        "total",
        "failure_rate",
    }
    assert data["total"] == 0
    assert data["failure_rate"] == 0.0


def test_run_swap_expiry_sweep_tool_requires_token_and_returns_counts(mcp_db, monkeypatch):
    monkeypatch.setattr(mcp_server.settings, "mcp_admin_token", "test-secret")
    with pytest.raises(PermissionError):
        mcp_server.run_swap_expiry_sweep_tool(token="wrong-token")

    result = mcp_server.run_swap_expiry_sweep_tool(token="test-secret")
    assert result == {"warned": 0, "expired": 0, "purged": 0}
