# services/reasoning_service.py
import random

def analyze_requirement(requirement, code_summary):
    """
    Simulates AI reasoning logic between the given requirement
    and the summarized code files.
    """

    if not code_summary or "error" in code_summary:
        return {
            "classification": "Unknown",
            "impact_level": "Low",
            "reasoning": "No valid code files were analyzed.",
            "affected_files": [],
            "suggested_changes": ["Check ZIP contents and retry."]
        }

    # Simple heuristic matching
    affected = []
    for file, summary in code_summary.items():
        if any(word in requirement.lower() for word in summary.lower().split()):
            affected.append(file)

    if not affected:
        affected = random.sample(list(code_summary.keys()), min(2, len(code_summary)))

    # Randomized risk classification for demo
    risk_levels = ["Low", "Medium", "High"]
    impact_types = ["Functional", "Security", "Performance", "Maintainability"]

    reasoning = (
        f"The requirement '{requirement}' likely affects "
        f"{', '.join(affected)} due to changes in {random.choice(['logic', 'data handling', 'validation'])}."
    )

    return {
        "classification": random.choice(impact_types),
        "impact_level": random.choice(risk_levels),
        "reasoning": reasoning,
        "affected_files": affected,
        "suggested_changes": [
            "Review related modules and update logic as needed.",
            "Re-test after modification."
        ]
    }
