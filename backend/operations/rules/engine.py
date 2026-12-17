"""Load and evaluate DineFlow's local policy catalog. No network calls are made."""
from __future__ import annotations
import importlib
import pkgutil
from typing import Any
from . import catalog


def load_policy_catalog() -> list[dict[str, Any]]:
    """Import every policy pack and return its immutable-style rule records."""
    records: list[dict[str, Any]] = []
    for module_info in pkgutil.iter_modules(catalog.__path__):
        if module_info.name.startswith("pack_"):
            module = importlib.import_module(f"{catalog.__name__}.{module_info.name}")
            records.extend(module.POLICIES)
    return records


def _matches(value: float, operator: str, threshold: float) -> bool:
    """Apply a deliberately small operator set; unknown operators never match."""
    if operator == "gt": return value > threshold
    if operator == "gte": return value >= threshold
    if operator == "lt": return value < threshold
    if operator == "lte": return value <= threshold
    if operator == "eq": return value == threshold
    if operator == "neq": return value != threshold
    return False


def evaluate_policies(metrics: dict[str, Any], domain: str | None = None) -> list[dict[str, Any]]:
    """Evaluate available numeric metrics and return actionable local alerts."""
    alerts: list[dict[str, Any]] = []
    for policy in load_policy_catalog():
        if domain and policy["domain"] != domain:
            continue
        raw = metrics.get(policy["metric"])
        if raw is None:
            continue
        try:
            value = float(raw)
        except (TypeError, ValueError):
            continue
        if _matches(value, policy["operator"], float(policy["threshold"])):
            alerts.append({
                "code": policy["code"], "domain": policy["domain"],
                "severity": policy["severity"], "metric": policy["metric"],
                "observed": value, "threshold": policy["threshold"],
                "message": policy["message"], "recommended_action": policy["action"],
                "weight": policy["weight"],
            })
    return sorted(alerts, key=lambda item: (item["severity"] != "critical", -item["weight"]))
