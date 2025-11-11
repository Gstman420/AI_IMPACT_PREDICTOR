# services/impact_service.py
import json, re, ast
from models.model_loader import ollama_generate

REASONER_MODEL = "mistral"
CODER_MODEL = "deepseek-coder:1.3b"

# ------------------------
# Category Keyword Definitions
# ------------------------
CATEGORY_KEYWORDS = {
    "Security": ["encrypt", "encryption", "hash", "secure", "token", "otp", "mfa", "auth", "login", "jwt", "password"],
    "Performance": ["optimize", "performance", "latency", "throughput", "speed", "load time", "cache", "index", "query", "profiling"],
    "Maintainability": ["log", "logging", "observability", "refactor", "cleanup", "debug", "monitor", "telemetry"],
    "Compliance": ["gdpr", "hipaa", "audit", "policy", "retention", "consent", "compliance", "pii", "anonymize"],
    "Functional": ["add", "feature", "create", "support", "enable", "implement", "new", "workflow", "endpoint"],
}

# ------------------------
# File Category Hints
# ------------------------
FILE_HINTS = {
    "Security": ["auth", "login", "token", "encryption", "crypto", "password", "session"],
    "Performance": ["db", "database", "repo", "cache", "index", "query", "api", "report", "dashboard"],
    "Maintainability": ["log", "logger", "monitor", "telemetry", "utils", "common", "config"],
    "Compliance": ["policy", "gdpr", "audit", "retention", "pii", "privacy"],
    "Functional": ["controller", "service", "handler", "view", "route", "main"],
}

DISALLOWED_BY_CATEGORY = {
    "Performance": ["encryption.py", "crypto.py", "auth.py"],
    "Maintainability": [],
    "Functional": [],
    "Compliance": [],
    "Security": [],
}

SYSTEM_PROMPT = """You are an advanced AI System Impact Analyzer.
You receive:
1) A software requirement.
2) Summaries of source files.

Analyze and classify the change.

Rules:
- If requirement contains: encrypt/login/auth/secure/token/password/otp/mfa -> Security
- optimize/performance/latency/load time/cache/index/query -> Performance
- log/refactor/maintain/debug/monitor -> Maintainability
- gdpr/audit/compliance/regulation/hipaa -> Compliance
- else -> Functional

Output valid JSON ONLY:
{
  "classification": "<Functional|Security|Performance|Maintainability|Compliance>",
  "impact_level": "<Low|Medium|High>",
  "affected_files": ["file1.py", "file2.py"],
  "reasoning": ["...", "..."],
  "suggested_changes": ["...", "..."],
  "summary": "One sentence."
}
Be specific and tie reasoning to the file summaries.
"""

# ------------------------
# Main Analyzer
# ------------------------
def analyze_requirement(requirement: str, code_summaries: dict):
    context = "\n".join([f"- {fname}: {desc}" for fname, desc in code_summaries.items()])

    base_prompt = f"""{SYSTEM_PROMPT}

Requirement:
{requirement}

Codebase summaries:
{context}
"""

    # Step 1️⃣: LLM-based reasoning
    raw = ollama_generate(REASONER_MODEL, base_prompt)

    # Step 2️⃣: Normalize to JSON format
    refine_prompt = f"Return strict JSON only (no explanations):\n\n{raw}"
    refined = ollama_generate(CODER_MODEL, refine_prompt)
    result = _safe_json_parse(refined) or {}

    # Step 3️⃣: Apply smart fallback heuristics
    if not result.get("classification"):
        result["classification"] = _infer_classification(requirement)
    if not result.get("impact_level"):
        result["impact_level"] = _infer_impact(requirement, result["classification"])

    ranked = _rank_files(requirement, result["classification"], code_summaries)
    merged = _merge_files(result.get("affected_files", []), ranked)
    result["affected_files"] = merged[:3] if merged else list(code_summaries.keys())[:2]

    if not result.get("reasoning"):
        result["reasoning"] = _default_reasoning(requirement, result["classification"])
    if not result.get("suggested_changes"):
        result["suggested_changes"] = _default_suggestions(result["classification"])

    if not result.get("summary"):
        result["summary"] = f"{result['classification']} change with {result['impact_level']} impact affecting {', '.join(result['affected_files'])}."

    return result

# ------------------------
# Heuristic Support Functions
# ------------------------
def _infer_classification(req: str) -> str:
    r = req.lower()
    for cat, kws in CATEGORY_KEYWORDS.items():
        if any(k in r for k in kws):
            return cat
    return "Functional"


def _infer_impact(req: str, classification: str) -> str:
    """Context-aware impact scaling."""
    r = req.lower()
    # Low impact UI/text-only keywords
    low_contexts = ["ui", "interface", "text", "message", "label", "frontend", "button", "color", "display"]
    # Medium impact non-critical keywords
    medium_contexts = ["update", "refactor", "optimize", "logging", "monitoring", "query", "improve"]
    # High impact sensitive keywords
    high_contexts = ["encrypt", "decryption", "token", "password", "mfa", "multi-factor", "authentication", "authorization", "data breach"]

    if classification == "Security":
        if any(term in r for term in high_contexts):
            return "High"
        elif any(term in r for term in medium_contexts):
            return "Medium"
        else:
            return "Low"

    elif classification == "Performance":
        if any(term in r for term in ["optimize", "latency", "speed", "throughput", "load time", "cache"]):
            return "High"
        return "Medium"

    elif classification == "Maintainability":
        if any(term in r for term in ["refactor", "logging", "debug", "monitor", "trace"]):
            return "Low"
        return "Medium"

    elif classification == "Compliance":
        return "High"

    elif classification == "Functional":
        if any(term in r for term in low_contexts):
            return "Low"
        elif any(term in r for term in medium_contexts):
            return "Medium"
        return "Medium"

    return "Medium"


def _rank_files(requirement: str, category: str, summaries: dict):
    r = requirement.lower()
    cat_hints = set(FILE_HINTS.get(category, []))
    token_set = set(_tokenize(r))
    scored = []
    for fname, desc in summaries.items():
        name_tokens = set(_tokenize(fname))
        desc_tokens = set(_tokenize(str(desc)))
        score = len((name_tokens | desc_tokens) & token_set)
        if any(h in fname.lower() for h in cat_hints):
            score += 2
        scored.append((score, fname))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [f for _, f in scored if _is_code_file(f)]


def _merge_files(llm_files, ranked_files):
    seen, out = set(), []
    for f in (llm_files + ranked_files):
        if f and f not in seen and _is_code_file(f):
            out.append(f)
            seen.add(f)
    return out

# ------------------------
# Default Reasoning / Suggestions
# ------------------------
def _default_reasoning(req, category):
    if category == "Performance":
        return [
            "Optimizing data retrieval affects backend query paths and caching layers.",
            "Changes reduce latency and improve system responsiveness under load."
        ]
    if category == "Security":
        return [
            "Security changes impact sensitive data handling and authentication logic.",
            "Encryption, token management, and session validation may require review."
        ]
    if category == "Maintainability":
        return [
            "Improved logging enhances debuggability and operational visibility.",
            "Refactoring reduces code complexity and increases stability."
        ]
    if category == "Compliance":
        return [
            "Compliance updates ensure data policies align with privacy regulations.",
            "Audit and logging mechanisms should be enforced."
        ]
    return [
        f"The requirement '{req}' introduces new logic or modifies existing functionality.",
        "Ensure dependent modules and workflows adapt accordingly."
    ]


def _default_suggestions(category):
    if category == "Performance":
        return ["Add indexing and caching.", "Profile and refactor slow endpoints."]
    if category == "Security":
        return ["Harden authentication logic.", "Perform security audit and penetration testing."]
    if category == "Maintainability":
        return ["Add structured logging and monitoring.", "Enhance alerting and code documentation."]
    if category == "Compliance":
        return ["Implement audit logging.", "Validate data retention and anonymization policies."]
    return ["Update related business logic.", "Add unit and integration tests."]

# ------------------------
# Helpers
# ------------------------
def _tokenize(text: str):
    return re.findall(r"[a-z0-9_]+", text.lower())

def _is_code_file(fname: str):
    return any(fname.endswith(ext) for ext in [".py", ".js", ".ts", ".java", ".cpp", ".c", ".tsx", ".jsx"])

def _safe_json_parse(text):
    try:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            return json.loads(match.group(0))
    except Exception:
        return None
    return None
