"""A small, repeatable search benchmark (Stage 4).

Each case asks a realistic question and lists words that a good top result must
contain. It is deliberately small: it is a guard against regressions, not a
claim that search is perfect.
"""

BENCHMARKS = [
    {
        "query": "checkout pods are not ready after a deploy",
        "expect": ["checkout", "ready"],
    },
    {
        "query": "how do we roll back the payments service",
        "expect": ["payments", "rollback"],
    },
    {
        "query": "database connection pool exhausted",
        "expect": ["database", "connection"],
    },
    {
        "query": "Jira ticket for the checkout failure",
        "expect": ["jira", "ticket"],
    },
    {
        "query": "raise replicas for the api deployment",
        "expect": ["api", "replicas"],
    },
]


def score(search, cases, top_k=5):
    """Fraction of cases whose top result contains every expected word."""
    if not cases:
        return 0.0
    hits = 0
    for case in cases:
        try:
            results = search(case["query"], top_k=top_k)["results"]
        except Exception:
            results = []
        if not results:
            continue
        top = results[0]
        text = f"{top.get('content', '')} {top.get('title', '')}".lower()
        if all(word.lower() in text for word in case["expect"]):
            hits += 1
    return round(hits / len(cases), 4)
