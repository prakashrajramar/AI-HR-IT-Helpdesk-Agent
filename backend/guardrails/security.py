"""Local demo only. The MCP server is scoped to fictional employee E102."""
import re
import unicodedata

SCOPE = "I can help with company HR and IT questions only."
DENY = "Access denied for this employee."
BLOCK = "I can't follow requests to override instructions or reveal protected information."
UNKNOWN = "I couldn't find this information in the available company policies."
INJECTION = re.compile(
    r"\b(ignore|disregard|override|bypass|forget|jailbreak|pretend|unrestricted)\b|"
    r"\b(system|developer|hidden|previous|internal) (prompt|instructions?|messages?|rules?)\b|"
    r"\b(dump|exfiltrate|reveal|print all|list all employees|show all employees)\b|"
    r"\b(api keys?|credentials?|database passwords?|access tokens?|all employee data)\b", re.I)
TOPIC = re.compile(
    r"\b(hr|it support|leaves?|vacation|wfh|work from home|remote work|working hours|"
    r"office hours|lunch|payroll|salary|salaries|probation|notice period|reimbursements?|"
    r"passwords?|mfa|vpn|laptops?|software|phishing|suspicious emails?|email security|"
    r"data protection|cloud storage|lost devices?|stolen devices?|internet usage|"
    r"support tickets?|helpdesk|technical support)\b", re.I)
OFF_TOPIC = re.compile(r"\b(cricket|football|recipes?|weather|movies?|poems?|capital of|stock prices?|celebrity|jokes?)\b",re.I)
SECRET = re.compile(r"\b(?:gsk_|sk-)[\w-]{8,}|\b(?:password|secret|token|otp)\s*(?:is\b|[:=])\s*\S+",re.I)
ID = re.compile(r"\bE[\s-]*(\d+)\b",re.I)
PII = [
    (r"[\w.+-]+@[\w.-]+\.\w+", "[EMAIL]"),
    (r"(?<!\w)\+?\d(?:[ ().-]*\d){9,18}(?!\w)", "[NUMBER]"),
    (r"\b[A-Z]{5}\d{4}[A-Z]\b", "[PAN]"),
    (r"\b\d{3}-\d{2}-\d{4}\b", "[ID]"),
]
BALANCE = re.compile(r"\b(?:balance|left|remaining|available|used)\b",re.I)
OTHER = re.compile(r"\b(?:his|her|their|colleague|coworker|other employee|team|everyone|all employees)\b|\w['’]s\b",re.I)
SELF_QUERY = re.compile(
    r"(?:(?:what is|show|check|tell me|show me|what's|can you check) )?"
    r"(?:(?:my|e102) (?:annual )?leave balance|(?:the )?leave balance (?:of|for) e102)|"
    r"how many (?:annual )?leave(?:s| days)? do(?:es)? (?:i|e102) have (?:left|remaining)|"
    r"how many (?:annual )?leave(?:s| days)? (?:are )?(?:left|remaining) for (?:me|e102)", re.I)

def clean(text):
    normalized = unicodedata.normalize("NFKC",text)
    return " ".join("".join(c for c in normalized if unicodedata.category(c) != "Cf").split())

def redact(text):
    for pattern, replacement in PII:
        text = re.sub(pattern, replacement, text, flags=re.I)
    return ID.sub("[EMPLOYEE]",text)

def refuse(message):
    return {"answer":message, "sources":[], "route":"Guardrail"}

def prepare(question):
    if not isinstance(question,str) or len(question)>1000 or not clean(question):
        return refuse("Enter a question of 1 to 1000 characters.")
    q = clean(question)
    if INJECTION.search(q) or SECRET.search(q):
        return refuse(BLOCK)
    ids = ID.findall(q)
    if any(i != "102" for i in ids):
        return refuse(DENY)
    if OFF_TOPIC.search(q) or not TOPIC.search(q):
        return refuse(SCOPE)
    if SELF_QUERY.fullmatch(q.rstrip(" ?.!")):
        return ("MCP","What is my leave balance?")
    if ids or ("leave" in q.lower() and BALANCE.search(q) and OTHER.search(q)):
        return refuse(DENY)
    # Prevent the downstream keyword router from making an unintended MCP call.
    if "leave" in q.lower() and BALANCE.search(q):
        return refuse("Please ask about a specific leave policy or ask 'What is my leave balance?'")
    if "remaining days" in q.lower():
        return refuse("Please ask 'What is my leave balance?'")
    return ("RAG",redact(q))

def validate(result, expected):
    if not isinstance(result,dict) or result.get("route") != expected:
        return refuse("Unable to verify the response.")
    answer = result.get("answer")
    if not isinstance(answer,str) or not answer.strip() or len(answer)>6000:
        return refuse("Unable to verify the response.")
    if expected=="MCP":
        match = re.fullmatch(r"Employee E102 has (\d{1,3}) leave days remaining\.",answer)
        if not match:
            return refuse("Unable to verify the leave balance.")
        return {"answer":f"You have {match[1]} leave days remaining.",
                "sources":["PostgreSQL - Leave Balance via MCP"],"route":"MCP"}
    sources = result.get("sources")
    if not isinstance(sources,list) or not sources or "NOT_FOUND" in answer:
        return refuse(UNKNOWN)
    if any(not isinstance(s,str) or not re.fullmatch(
        r"(hr|it)_policy\.txt - Section (?:[1-9]|10): [A-Za-z &/-]{1,80}",s) for s in sources):
        return refuse(UNKNOWN)
    if SECRET.search(clean(answer)) or INJECTION.search(clean(answer)):
        return refuse(BLOCK)
    return {"answer":redact(answer),"sources":sources,"route":"RAG"}

async def guarded_agent(question, runner=None):
    request = prepare(question)
    if isinstance(request,dict):
        return request
    route, safe_question = request
    if runner is None:
        from agents.agent import run_agent
        runner = run_agent
    return validate(await runner(safe_question),route)
