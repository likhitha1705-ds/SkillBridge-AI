import json
import re
from .ollama_client import ollama_client

QUESTION_BANK: dict[str, list[dict]] = {
    "HR": [
        {
            "question": "Tell me about a challenging project or technical problem you faced and how you resolved it.",
            "keywords": ["problem", "action", "result", "learned", "team", "debug", "built", "deadline"],
            "sample_answer": "Use the STAR method: describe the project context, the specific bottleneck you diagnosed, the concrete steps you implemented, and the measurable outcome or lesson learned.",
            "time_limit_sec": 120,
        },
        {
            "question": "Why are you interested in this role and how do your skills align with a fast-paced engineering team?",
            "keywords": ["skills", "learn", "project", "team", "impact", "growth", "technology"],
            "sample_answer": "Connect 2 specific technical strengths you have demonstrated in projects with the company's engineering goals and your eagerness to learn production workflows.",
            "time_limit_sec": 90,
        },
        {
            "question": "Describe a time you received critical feedback. How did you respond and improve?",
            "keywords": ["feedback", "listen", "improve", "change", "result", "perspective"],
            "sample_answer": "Show humility, active listening, concrete steps taken to address the feedback, and a positive outcome.",
            "time_limit_sec": 90,
        },
    ],
    "Technical": [
        {
            "question": "Explain the difference between a process and a thread, and when multithreading helps vs hurts performance.",
            "keywords": ["memory", "shared", "context switch", "cpu", "io", "concurrency", "lock", "deadlock"],
            "sample_answer": "Processes have isolated memory spaces while threads share heap memory within a process. Threads speed up I/O-bound tasks; excessive threads or lock contention cause context-switching overhead.",
            "time_limit_sec": 120,
        },
        {
            "question": "How does indexing improve database query performance, and what are the trade-offs of adding too many indexes?",
            "keywords": ["b-tree", "lookup", "read", "write", "insert", "update", "storage", "scan"],
            "sample_answer": "Indexes (commonly B-Trees) turn full table scans into logarithmic lookups, speeding up SELECTs, but slow down INSERT/UPDATE/DELETE operations and consume extra disk space.",
            "time_limit_sec": 120,
        },
        {
            "question": "What makes an API truly RESTful, and how do you handle authentication, pagination, and rate limiting?",
            "keywords": ["stateless", "http", "status", "jwt", "token", "pagination", "cursor", "rate limit"],
            "sample_answer": "REST uses stateless HTTP methods and resource URIs with proper status codes. Secure with JWT/OAuth2, paginate large lists with limit/offset or cursors, and enforce per-client rate limits.",
            "time_limit_sec": 120,
        },
    ],
    "Python": [
        {
            "question": "Explain Python's GIL (Global Interpreter Lock) and how you handle CPU-bound vs I/O-bound concurrency.",
            "keywords": ["gil", "thread", "multiprocessing", "asyncio", "cpu", "io", "interpreter", "parallel"],
            "sample_answer": "The GIL allows only one thread to execute Python bytecode at a time per process. Use asyncio or threading for I/O-bound tasks, and multiprocessing for CPU-bound parallelism.",
            "time_limit_sec": 120,
        },
        {
            "question": "What is the difference between a list, tuple, set, and generator in Python, and when should you use each?",
            "keywords": ["mutable", "immutable", "hash", "o(1)", "lazy", "yield", "memory", "ordered"],
            "sample_answer": "Lists are mutable sequences, tuples are immutable, sets provide O(1) average lookup for unique items, and generators yield items lazily with constant memory footprint.",
            "time_limit_sec": 110,
        },
        {
            "question": "How do decorators and context managers (`with` statement) work in Python?",
            "keywords": ["wrapper", "function", "enter", "exit", "resource", "cleanup", "closure"],
            "sample_answer": "Decorators wrap functions to extend behavior without modifying source code. Context managers implement __enter__ and __exit__ (or @contextmanager) to guarantee resource cleanup.",
            "time_limit_sec": 110,
        },
    ],
    "Java": [
        {
            "question": "Explain JVM, JRE, and JDK, and how Java achieves platform independence.",
            "keywords": ["bytecode", "jvm", "compile", "class", "jre", "jdk", "platform"],
            "sample_answer": "JDK includes dev tools + JRE; JRE includes libraries + JVM. Javac compiles source to platform-neutral bytecode, which the OS-specific JVM interprets/JIT-compiles.",
            "time_limit_sec": 110,
        },
        {
            "question": "Compare HashMap, LinkedHashMap, and ConcurrentHashMap in Java. How does HashMap handle collisions?",
            "keywords": ["hashcode", "equals", "bucket", "tree", "thread", "lock", "order"],
            "sample_answer": "HashMap uses hashCode/equals with linked lists/red-black trees in buckets (Java 8+). LinkedHashMap preserves insertion order. ConcurrentHashMap provides thread-safe segmented/CAS updates.",
            "time_limit_sec": 120,
        },
        {
            "question": "What is the difference between an abstract class and an interface in modern Java?",
            "keywords": ["multiple", "inheritance", "default", "state", "constructor", "implements", "extends"],
            "sample_answer": "Abstract classes can hold instance state and constructors (single inheritance), while interfaces support multiple inheritance of type and default/static methods.",
            "time_limit_sec": 100,
        },
    ],
    "SQL": [
        {
            "question": "Explain INNER JOIN, LEFT JOIN, and how you would find customers who have never placed an order.",
            "keywords": ["left join", "null", "where", "matching", "not exists", "null check"],
            "sample_answer": "Use LEFT JOIN from customers to orders and filter WHERE orders.customer_id IS NULL (or use NOT EXISTS) to isolate unmatched rows.",
            "time_limit_sec": 110,
        },
        {
            "question": "What is the difference between WHERE and HAVING, and how do window functions like ROW_NUMBER() and RANK() differ?",
            "keywords": ["group by", "aggregate", "row_number", "rank", "tie", "partition", "filter"],
            "sample_answer": "WHERE filters rows before GROUP BY; HAVING filters grouped aggregates. ROW_NUMBER assigns unique sequential numbers, while RANK leaves gaps on ties.",
            "time_limit_sec": 120,
        },
        {
            "question": "How do database normalization (1NF, 2NF, 3NF) and ACID properties protect data integrity?",
            "keywords": ["redundancy", "dependency", "atomicity", "consistency", "isolation", "durability", "transaction"],
            "sample_answer": "Normalization removes update/delete anomalies by eliminating transitive dependencies. ACID guarantees atomic, consistent, isolated, and durable transactions.",
            "time_limit_sec": 120,
        },
    ],
    "Web Development": [
        {
            "question": "Explain how React's Virtual DOM, reconciliation, and useEffect cleanup prevent bugs and unnecessary renders.",
            "keywords": ["virtual dom", "diff", "key", "useeffect", "cleanup", "memory leak", "state", "dependency"],
            "sample_answer": "React diffs lightweight Virtual DOM trees using stable keys to batch minimal real DOM updates. Returning a cleanup function in useEffect clears timers/subscriptions.",
            "time_limit_sec": 120,
        },
        {
            "question": "What happens from the moment a user enters a URL in the browser until the page finishes rendering?",
            "keywords": ["dns", "tcp", "tls", "http", "html", "dom", "cssom", "render"],
            "sample_answer": "DNS resolution -> TCP/TLS handshake -> HTTP request/response -> HTML/CSS parsing into DOM & CSSOM -> render tree -> layout & paint.",
            "time_limit_sec": 120,
        },
        {
            "question": "How do CORS, CSRF, and XSS differ, and how do you defend against each?",
            "keywords": ["origin", "header", "sanitize", "escape", "token", "httponly", "csp"],
            "sample_answer": "CORS controls cross-origin resource sharing via server headers. XSS is prevented by escaping/CSP; CSRF is mitigated with SameSite cookies and anti-CSRF tokens.",
            "time_limit_sec": 120,
        },
    ],
    "AI/ML": [
        {
            "question": "Explain the bias-variance trade-off and how you detect and fix overfitting in a supervised model.",
            "keywords": ["overfitting", "underfitting", "regularization", "cross-validation", "variance", "bias", "training", "validation"],
            "sample_answer": "High bias underfits; high variance overfits training noise. Detect via train/val gap and fix with cross-validation, L1/L2 regularization, dropout, or more data.",
            "time_limit_sec": 120,
        },
        {
            "question": "Why is accuracy misleading on imbalanced classification datasets, and which metrics should you use instead?",
            "keywords": ["precision", "recall", "f1", "roc", "auc", "confusion matrix", "imbalance", "minority"],
            "sample_answer": "On 99:1 imbalanced data, predicting the majority class gives 99% accuracy. Use Precision, Recall, F1-score, PR-AUC, and confusion matrix analysis.",
            "time_limit_sec": 110,
        },
        {
            "question": "How does TF-IDF work compared to dense embeddings for semantic text matching?",
            "keywords": ["term frequency", "inverse document", "sparse", "semantic", "cosine", "vector", "synonym"],
            "sample_answer": "TF-IDF scores exact keyword rarity with sparse vectors; dense embeddings capture semantic meaning and synonyms in continuous vector space.",
            "time_limit_sec": 110,
        },
    ],
    "Software Testing": [
        {
            "question": "Explain the Testing Pyramid and how you decide what belongs in unit, integration, and E2E tests.",
            "keywords": ["unit", "integration", "e2e", "fast", "mock", "coverage", "flaky", "pyramid"],
            "sample_answer": "Many fast isolated unit tests at the base, moderate API/DB integration tests in the middle, and focused critical-path E2E browser tests at the top.",
            "time_limit_sec": 110,
        },
        {
            "question": "How do you write effective boundary value and equivalence partitioning test cases for a login/payment API?",
            "keywords": ["boundary", "equivalence", "edge", "invalid", "status code", "null", "length"],
            "sample_answer": "Group valid/invalid input classes and test exact boundaries (min-1, min, max, max+1), empty payloads, auth failures, and idempotency.",
            "time_limit_sec": 110,
        },
        {
            "question": "What causes flaky UI automation tests in Selenium or Playwright, and how do you eliminate them?",
            "keywords": ["wait", "explicit", "selector", "race", "network", "deterministic", "data"],
            "sample_answer": "Avoid fixed sleeps; use auto-waiting/explicit conditions, stable data-testid selectors, and isolated test fixtures.",
            "time_limit_sec": 110,
        },
    ],
    "Company-Specific": [
        {
            "question": "You are designing a placement portal for 50,000 students in Bengaluru. How would you handle peak result-day traffic?",
            "keywords": ["cache", "redis", "cdn", "load balancer", "index", "read replica", "queue", "rate limit"],
            "sample_answer": "Use CDN for static assets, Redis caching for hot read queries, DB read replicas with indexed lookups, load balancing, and async queues for heavy exports.",
            "time_limit_sec": 150,
        },
        {
            "question": "Given an array of stock prices, how do you find maximum profit from one buy and one sell in O(n) time?",
            "keywords": ["min", "profit", "single pass", "o(n)", "o(1)", "track", "greedy"],
            "sample_answer": "Track the running minimum price seen so far and update max_profit = max(max_profit, price - min_price) in a single O(n) pass with O(1) space.",
            "time_limit_sec": 120,
        },
        {
            "question": "How do you debug a production API endpoint that suddenly becomes 10x slower for only 5% of users?",
            "keywords": ["logs", "metrics", "trace", "query", "n+1", "payload", "skew", "latency"],
            "sample_answer": "Inspect distributed traces and p95/p99 metrics, correlate slow requests with tenant data skew, N+1 DB queries, or external timeouts, and reproduce safely.",
            "time_limit_sec": 120,
        },
    ],
}


def get_questions_for_session(category: str, target_company: str = "General Tech") -> list[dict]:
    questions = QUESTION_BANK.get(category, QUESTION_BANK["Technical"])
    out = []
    for idx, q in enumerate(questions):
        q_copy = dict(q)
        if category == "Company-Specific" and target_company and target_company != "General Tech" and idx == 0:
            q_copy["question"] = f"[{target_company} Scenario] " + q_copy["question"]
        out.append(q_copy)
    return out


async def evaluate_interview_answer(
    category: str,
    question_obj: dict,
    user_answer: str,
    duration_seconds: int = 60,
) -> dict:
    """Evaluate answer via local Ollama if available, plus structured deterministic rubric."""
    clean_ans = (user_answer or "").strip()
    words = re.findall(r"\b\w+\b", clean_ans.lower())
    word_count = len(words)

    keywords = question_obj.get("keywords", [])
    matched_kw = [kw for kw in keywords if kw in clean_ans.lower()]
    kw_ratio = len(matched_kw) / max(1, len(keywords))

    # Communication score based on structure, clarity, and completeness
    has_structure = any(m in clean_ans.lower() for m in ["first", "because", "example", "for instance", "therefore", "however", "step"])
    if word_count < 12:
        comm_score = 32.0
        comm_feedback = "Answer is too brief. Aim for 3–5 clear sentences with an example or concrete mechanism."
    elif word_count < 30:
        comm_score = 58.0 + (8.0 if has_structure else 0.0)
        comm_feedback = "Clear start, though expanding with a concrete trade-off or example will sound much stronger."
    elif word_count <= 180:
        comm_score = 78.0 + (12.0 if has_structure else 4.0)
        comm_feedback = "Well-paced and structured response with appropriate technical depth."
    else:
        comm_score = 72.0
        comm_feedback = "Good detail; try tightening key points slightly so interviewers grasp the core takeaway faster."

    # Technical correctness score
    if word_count < 8:
        tech_score = 25.0
    else:
        tech_score = min(96.0, round(30.0 + kw_ratio * 66.0, 1))

    overall = round(tech_score * 0.65 + comm_score * 0.35, 1)
    missing_kw = [k for k in keywords if k not in matched_kw]

    correctness_feedback = (
        f"Covered {len(matched_kw)}/{len(keywords)} key technical concepts"
        + (f" ({', '.join(matched_kw)})." if matched_kw else ".")
        + (f" Consider also mentioning: {', '.join(missing_kw[:3])}." if missing_kw else " Excellent concept coverage!")
    )
    improved_answer = question_obj.get("sample_answer", "")
    used_ollama = False

    # Optional Ollama refinement
    prompt = (
        f"Evaluate this {category} interview answer.\n"
        f"Question: {question_obj['question']}\n"
        f"Candidate Answer: {clean_ans}\n"
        f"Return JSON with keys: correctness_feedback, communication_feedback, improved_answer (concise)."
    )
    ai_raw, ai_ok = await ollama_client.generate(prompt, "Respond with valid compact JSON only.")
    if ai_ok and ai_raw:
        try:
            match = re.search(r"\{.*\}", ai_raw, re.S)
            if match:
                parsed = json.loads(match.group(0))
                correctness_feedback = parsed.get("correctness_feedback", correctness_feedback)
                comm_feedback = parsed.get("communication_feedback", comm_feedback)
                improved_answer = parsed.get("improved_answer", improved_answer)
                used_ollama = True
        except Exception:
            pass

    return {
        "evaluation_score": overall,
        "technical_score": round(tech_score, 1),
        "communication_score": round(comm_score, 1),
        "correctness_feedback": correctness_feedback,
        "communication_feedback": comm_feedback,
        "improved_answer": improved_answer,
        "matched_concepts": matched_kw,
        "missing_concepts": missing_kw[:4],
        "used_ollama": used_ollama,
    }

