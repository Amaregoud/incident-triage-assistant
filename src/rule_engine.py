import json

# Load rules from JSON file
def load_rules(file_path):
    with open(file_path, 'r') as f:
        data = json.load(f)
        return data["rules"]


# Evaluate condition like "cpu_usage > 90"
def evaluate_condition(condition, alert_data):
    try:
        return eval(condition, {}, alert_data)
    except Exception as e:
        print(f"Error evaluating condition: {condition}")
        return False


# Apply all rules to alert data
def apply_rules(alert_data, rules):
    matched_rules = []

    for rule in rules:
        condition = rule["condition"]

        if evaluate_condition(condition, alert_data):
            matched_rules.append(rule)

    return matched_rules