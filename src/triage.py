import json
import os
from datetime import datetime
from colorama import Fore, init

from rule_engine import load_rules, apply_rules

init(autoreset=True)


# Severity calculation
def get_final_severity(results):
    if any(r["severity"] == "HIGH" for r in results):
        return "HIGH"
    elif any(r["severity"] == "MEDIUM" for r in results):
        return "MEDIUM"
    else:
        return "LOW"


# Priority calculation
def calculate_priority(results):
    score = 0
    for r in results:
        if r["severity"] == "HIGH":
            score += 3
        elif r["severity"] == "MEDIUM":
            score += 2
        else:
            score += 1
    return score


# Load alert JSON
def load_alert(file_path):
    with open(file_path, 'r') as f:
        return json.load(f)


# Load runbook
def load_runbook():
    runbook = {}
    current_section = None

    with open("../runbook/runbook.md", "r") as f:
        for line in f:
            line = line.strip()

            if line.startswith("##"):
                current_section = line.replace("##", "").strip()
                runbook[current_section] = []

            elif line.startswith("-") and current_section:
                runbook[current_section].append(line[1:].strip())

    return runbook


# Generate report
def generate_report(alert, results):
    severity = get_final_severity(results)
    priority = calculate_priority(results)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    runbook = load_runbook()   # ✅ FIX: Load runbook here

    report_lines = []

    # Header
    report_lines.append("="*50)
    report_lines.append("🚨 INCIDENT TRIAGE REPORT 🚨")
    report_lines.append("="*50)

    # Info
    report_lines.append(f"Time          : {timestamp}")
    report_lines.append(f"Service       : {alert.get('service')}")
    report_lines.append(f"Status        : {alert.get('status')}")
    report_lines.append(f"Final Severity: {severity}")
    report_lines.append(f"Priority Score: {priority}")

    # Issues
    report_lines.append("\n⚠ Issues Found:")
    if results:
        for r in results:
            report_lines.append(f"- {r['message']}")
    else:
        report_lines.append("No issues detected")

    # Actions
    report_lines.append("\n✅ Suggested Actions:")
    if results:
        for r in results:
            report_lines.append(f"- {r['action']}")
    else:
        report_lines.append("No action needed")

    # 🔥 Runbook Integration (NEW)
    report_lines.append("\n📘 Runbook Suggestions:")

    if results:
        for r in results:
            title = r["name"]

            if title in runbook:
                report_lines.append(f"\n{title}:")
                for step in runbook[title]:
                    report_lines.append(f"  - {step}")
    else:
        report_lines.append("No runbook actions needed")

    # Checklist
    report_lines.append("\n📋 Checklist:")
    if results:
        for r in results:
            report_lines.append(f"[ ] {r['name']}")
    else:
        report_lines.append("[ ] System is healthy")

    report_lines.append("="*50 + "\n")

    # Print with colors
    for line in report_lines:
        if "INCIDENT TRIAGE REPORT" in line:
            print(Fore.RED + line)
        elif "Final Severity" in line:
            print(Fore.YELLOW + line)
        elif "Priority Score" in line:
            print(Fore.MAGENTA + line)
        elif "Issues Found" in line:
            print(Fore.RED + line)
        elif "Suggested Actions" in line:
            print(Fore.GREEN + line)
        elif "Runbook Suggestions" in line:
            print(Fore.BLUE + line)
        elif "Checklist" in line:
            print(Fore.CYAN + line)
        else:
            print(line)

    # Save to file
    with open("../output/reports.txt", "a", encoding="utf-8") as f:
        for line in report_lines:
            f.write(line + "\n")


# Main function (multi-alert)
def main():
    data_folder = "../data/"
    rules = load_rules("../rules/rules.json")

    files = os.listdir(data_folder)

    for file in files:
        if file.endswith(".json"):
            print(Fore.BLUE + f"\nProcessing: {file}")

            alert_path = os.path.join(data_folder, file)
            alert = load_alert(alert_path)

            results = apply_rules(alert, rules)

            generate_report(alert, results)


# Run program
if __name__ == "__main__":
    main()