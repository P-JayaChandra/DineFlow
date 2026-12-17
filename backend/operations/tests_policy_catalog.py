"""Fast smoke tests for the offline policy engine."""
from operations.rules import evaluate_policies, load_policy_catalog

def test_catalog_contains_large_domain_coverage():
    policies = load_policy_catalog()
    assert len(policies) >= 6000
    assert {row["domain"] for row in policies} >= {"inventory", "kitchen", "orders", "reservations", "staff", "billing", "quality", "guest", "analytics", "maintenance", "delivery", "menu", "security"}

def test_policy_engine_returns_structured_alerts():
    alerts = evaluate_policies({"stock_days": 0}, domain="inventory")
    assert isinstance(alerts, list)
    if alerts:
        assert {"code", "severity", "recommended_action"} <= set(alerts[0])
