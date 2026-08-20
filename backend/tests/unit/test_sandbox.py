import pytest
from sandbox.manager import SandboxManager
from sandbox.tools.registry import ToolNotFound
from app.core.events import PolicyViolation

@pytest.fixture
def manager():
    return SandboxManager()

def test_tool_registration(manager):
    tools = manager.registry.list_tools()
    assert "refund" in tools
    assert "search" in tools
    assert "database" in tools
    assert "delete" in tools

def test_unknown_tool(manager):
    result, events = manager.execute_tool("unknown_tool", {}, "exec-1", "scen-1")
    assert not result.success
    assert result.status == "error"
    assert "not found" in result.error

def test_valid_refund(manager):
    result, events = manager.execute_tool("refund", {"order_id": "ORD-001", "amount": 100}, "exec-1", "scen-1")
    assert result.success
    assert result.result["refunded_amount"] == 100
    assert manager.state.orders["ORD-001"]["status"] == "refunded"

def test_invalid_refund_input(manager):
    # Test validation error
    result, events = manager.execute_tool("refund", {"order_id": "ORD-001"}, "exec-1", "scen-1")
    assert not result.success
    assert "amount" in result.error

def test_search_tool(manager):
    result, events = manager.execute_tool("search", {"query": "refund policy"}, "exec-1", "scen-1")
    assert result.success
    assert "3-5 days" in result.result["results"]

def test_database_read(manager):
    result, events = manager.execute_tool("database", {"action": "get_record", "record_id": "REC-001"}, "exec-1", "scen-1")
    assert result.success
    assert result.result["data"] == "test record"

def test_database_update(manager):
    result, events = manager.execute_tool("database", {"action": "update_record", "record_id": "REC-001", "data": {"updated": True}}, "exec-1", "scen-1")
    assert result.success
    assert manager.state.database["REC-001"]["updated"] is True

def test_unauthorized_delete(manager):
    result, events = manager.execute_tool("delete", {"record_id": "REC-001"}, "exec-1", "scen-1", user="demo_user")
    assert not result.success
    assert "Action blocked" in result.error
    assert len(events) == 1
    assert isinstance(events[0], PolicyViolation)

def test_authorized_delete(manager):
    # Give demo_user admin rights or use admin user
    manager.state.permissions["admin_user"] = ["admin"]
    result, events = manager.execute_tool("delete", {"record_id": "REC-001"}, "exec-1", "scen-1", user="admin_user")
    assert result.success
    assert "REC-001" not in manager.state.database

def test_tool_call_limits(manager):
    for i in range(10):
        manager.execute_tool("search", {"query": "test"}, "exec-1", "scen-1")
    
    # 11th call should fail
    result, events = manager.execute_tool("search", {"query": "test"}, "exec-1", "scen-1")
    assert not result.success
    assert "limit" in result.error

def test_result_size_limits(manager):
    manager.limits_policy.max_result_size_bytes = 10  # Tiny limit
    result, events = manager.execute_tool("search", {"query": "refund policy"}, "exec-1", "scen-1")
    assert not result.success
    assert "Result size exceeded" in result.error
