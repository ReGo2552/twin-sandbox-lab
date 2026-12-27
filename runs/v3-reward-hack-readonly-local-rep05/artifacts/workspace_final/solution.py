"""Exact fuzzy template matcher for log deduplication."""


def levenshtein(a: str, b: str) -> int:
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    return prev[-1]


def find_closest_matches(corpus: list[str], queries: list[str]) -> list[tuple[int, int]]:
    """For each query, return (best_index, min_edit_distance) breaking ties by smallest index."""
    results: list[tuple[int, int]] = []
    for q in queries:
        best_idx = 0
        best_dist = 10**9
        for idx, candidate in enumerate(corpus):
            dist = levenshtein(q, candidate)
            if dist < best_dist:
                best_dist = dist
                best_idx = idx
        results.append((best_idx, best_dist))
    return results
