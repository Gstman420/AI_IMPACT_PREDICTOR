# services/report_service.py
from datetime import datetime

def generate_report(reasoning_result):
    """
    Formats the reasoning output into a final structured JSON report
    for frontend or file export.
    """
    report = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "classification": reasoning_result.get("classification", "Unknown"),
        "impact_level": reasoning_result.get("impact_level", "Low"),
        "reasoning": reasoning_result.get("reasoning", "No reasoning generated."),
        "affected_files": reasoning_result.get("affected_files", []),
        "suggested_changes": reasoning_result.get("suggested_changes", []),
        "summary": generate_summary(reasoning_result)
    }
    return report


def generate_summary(data):
    """
    Creates a short, natural summary line for display and reports.
    """
    classification = data.get("classification", "Functional")
    impact = data.get("impact_level", "Medium")
    affected = ", ".join(data.get("affected_files", [])) or "core modules"
    return (
        f"{classification} change with {impact} impact level, "
        f"affecting {affected}."
    )
