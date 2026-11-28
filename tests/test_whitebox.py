"""White-box unit tests covering all 8 independent basis paths of compute_sprint_workload."""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "app")))
from logic import compute_sprint_workload


BASIS_PATH_CASES = [
    {
        "id": "WB-01",
        "path": "1 -> 2(F) -> 8(T) -> 9 -> 15",
        "description": "Zero tasks in sprint -> Empty",
        "tasks": [],
        "capacity_limit": 40,
        "expected": {"total_hours": 0, "high_risk_count": 0, "sprint_status": "Empty"},
    },
    {
        "id": "WB-02",
        "path": "1 -> 2(T) -> 3(F) -> 2(F) -> 8(T) -> 9 -> 15",
        "description": "Only Done tasks -> ignored by active workload -> Empty",
        "tasks": [{"status": "Done", "priority": "High", "estimated_hours": 10}],
        "capacity_limit": 40,
        "expected": {"total_hours": 0, "high_risk_count": 0, "sprint_status": "Empty"},
    },
    {
        "id": "WB-03",
        "path": "1 -> 2(T) -> 3(T) -> 4 -> 5(F) -> 6(F) -> 2(F) -> 8(F) -> 10(T) -> 11(T) -> 12 -> 15",
        "description": "Active normal task within capacity and <= 2 high-risk -> Balanced",
        "tasks": [{"status": "Todo", "priority": "Medium", "estimated_hours": 10}],
        "capacity_limit": 40,
        "expected": {"total_hours": 10, "high_risk_count": 0, "sprint_status": "Balanced"},
    },
    {
        "id": "WB-04",
        "path": "1 -> 2(T) -> 3(T) -> 4 -> 5(T) -> 7 -> 2(F) -> 8(F) -> 10(T) -> 11(T) -> 12 -> 15",
        "description": "Single Critical task within capacity (1 high-risk) -> Balanced",
        "tasks": [{"status": "In Progress", "priority": "Critical", "estimated_hours": 8}],
        "capacity_limit": 40,
        "expected": {"total_hours": 8, "high_risk_count": 1, "sprint_status": "Balanced"},
    },
    {
        "id": "WB-05",
        "path": "1 -> 2(T) -> 3(T) -> 4 -> 5(F) -> 6(T) -> 7 -> 2(F) -> 8(F) -> 10(T) -> 11(T) -> 12 -> 15",
        "description": "Non-Critical task with hours > 20 within capacity -> Balanced (high_risk=1)",
        "tasks": [{"status": "Todo", "priority": "High", "estimated_hours": 25}],
        "capacity_limit": 40,
        "expected": {"total_hours": 25, "high_risk_count": 1, "sprint_status": "Balanced"},
    },
    {
        "id": "WB-06",
        "path": "1 -> ... -> 8(F) -> 10(T) -> 11(F) -> 13 -> 15",
        "description": "Hours <= capacity but > 2 Critical tasks -> Risky",
        "tasks": [
            {"status": "Todo", "priority": "Critical", "estimated_hours": 5},
            {"status": "Todo", "priority": "Critical", "estimated_hours": 5},
            {"status": "Review", "priority": "Critical", "estimated_hours": 5},
        ],
        "capacity_limit": 40,
        "expected": {"total_hours": 15, "high_risk_count": 3, "sprint_status": "Risky"},
    },
    {
        "id": "WB-07",
        "path": "1 -> ... -> 8(F) -> 10(F) -> 14 -> 15",
        "description": "Total active hours exceed capacity_limit -> Overloaded",
        "tasks": [
            {"status": "Todo", "priority": "Low", "estimated_hours": 20},
            {"status": "In Progress", "priority": "Medium", "estimated_hours": 25},
        ],
        "capacity_limit": 40,
        "expected": {"total_hours": 45, "high_risk_count": 1, "sprint_status": "Overloaded"},
    },
    {
        "id": "WB-08",
        "path": "Mixed loop: Done + Critical + >20h + Normal within exact boundary",
        "description": "Mixed statuses & priorities hitting exact capacity boundary (40 == 40)",
        "tasks": [
            {"status": "Done", "priority": "Critical", "estimated_hours": 30},
            {"status": "Todo", "priority": "Critical", "estimated_hours": 10},
            {"status": "In Progress", "priority": "Medium", "estimated_hours": 22},
            {"status": "Review", "priority": "Low", "estimated_hours": 8},
        ],
        "capacity_limit": 40,
        "expected": {"total_hours": 40, "high_risk_count": 2, "sprint_status": "Balanced"},
    },
]


def run_all():
    passed = 0
    for case in BASIS_PATH_CASES:
        actual = compute_sprint_workload(case["tasks"], case["capacity_limit"])
        ok = actual == case["expected"]
        status = "PASS" if ok else "FAIL"
        if ok:
            passed += 1
        print(f"[{status}] {case['id']} ({case['description']}) -> actual={actual}")
        assert ok, f"{case['id']} failed: expected {case['expected']}, got {actual}"
    print(f"\nWhite-box basis path suite: {passed}/{len(BASIS_PATH_CASES)} passed.")


if __name__ == "__main__":
    run_all()
