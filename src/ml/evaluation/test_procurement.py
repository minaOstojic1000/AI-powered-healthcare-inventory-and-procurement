import json

from optimization.procurement import (
    optimize_procurement
)


scenario = {

    "as_of_date": "2026-11-04",

    "available_stock": 110,

    "daily_forecast": [25] * 7,

    "safety_stock": 12,

    "lead_time_days": 4,

    "coverage_days": 7,

    "batches": [
        {
            "batch_id": 7,
            "expiry_date": "2026-11-06",
            "available_quantity": 30
        },
        {
            "batch_id": 9,
            "expiry_date": "2027-09-01",
            "available_quantity": 80
        }
    ],

    "expected_deliveries": [
        {
            "expected_date": "2026-11-09",
            "quantity": 40
        }
    ]
}


# TEST 1 - Potrebna nabavka

result = optimize_procurement(**scenario)

summary = {
    key: value
    for key, value in result.items()
    if key not in ["baseline", "optimized"]
}

print("TEST 1 - PROCUREMENT")
print(json.dumps(summary, indent=2))

assert result["action"] == "PURCHASE"
assert result["suggested_quantity"] == 42
assert result["order_by"] == "2026-11-04"
assert result["expected_arrival"] == "2026-11-08"

assert (
    result["optimized"]["total_unmet_demand"]
    == 0
)

assert (
    result["baseline"]["total_unmet_demand"]
    == 30
)

assert (
    result["optimized"]["timeline"][-1]
    ["remaining_stock"] == 12
)

assert result["urgent"] is False
assert result["coverage_truncated"] is True


# TEST 2 - Nabavka stize prekasno

late_scenario = {
    **scenario,
    "lead_time_days": 7
}

late_result = optimize_procurement(
    **late_scenario
)

print("\nTEST 2 - LATE PROCUREMENT")

print("Action:", late_result["action"])
print("Urgent:", late_result["urgent"])
print("Order by:", late_result["order_by"])

print(
    "Suggested quantity:",
    late_result["suggested_quantity"]
)

print(
    "Unmet demand before arrival:",
    late_result["expected_impact"]
    ["unmet_demand_before_arrival"]
)

assert late_result["urgent"] is True
assert late_result["suggested_quantity"] == 37

assert (
    late_result["expected_impact"]
    ["unmet_demand_before_arrival"] == 5
)


# TEST 3 - Dovoljne zalihe

safe_scenario = {
    **scenario,
    "available_stock": 300,
    "batches": [],
    "expected_deliveries": []
}

safe_result = optimize_procurement(
    **safe_scenario
)

print("\nTEST 3 - SUFFICIENT STOCK")

print("Action:", safe_result["action"])

assert safe_result["action"] == "NO_ACTION"

assert safe_result["suggested_quantity"] == 0


print("\nAll tests passed!")
