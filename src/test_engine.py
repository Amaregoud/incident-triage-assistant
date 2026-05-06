import json
from rule_engine import load_rules, apply_rules

# Load alert
with open("../data/sample_alert.json") as f:
    alert = json.load(f)

# Load rules
rules = load_rules("../rules/rules.json")

# Apply rules
results = apply_rules(alert, rules)

# Print results
print("Matched Rules:")
for r in results:
    print("-", r["name"])