import time
from collections import defaultdict, deque

# ---------- SLIDING WINDOW ----------
WINDOW = 60
SLIDING_LIMIT = 3
sliding_requests = defaultdict(deque)

def sliding_window(ip: str) -> bool:
    now = time.time()
    window = sliding_requests[ip]

    while window and window[0] <= now - WINDOW:
        window.popleft()

    if len(window) >= SLIDING_LIMIT:
        return False

    window.append(now)
    return True


# ---------- LEAKY BUCKET ----------
LEAK_RATE = 1
BUCKET_CAPACITY = 5

leaky_bucket = defaultdict(lambda: {
    "water": 0,
    "last_check": time.time()
})

def leaky_bucket(ip: str) -> bool:
    now = time.time()
    bucket = leaky_bucket[ip]

    elapsed = now - bucket["last_check"]
    leaked = elapsed * LEAK_RATE

    bucket["water"] = max(0, bucket["water"] - leaked)
    bucket["last_check"] = now

    if bucket["water"] >= BUCKET_CAPACITY:
        return False

    bucket["water"] += 1
    return True


# ---------- TOKEN BUCKET ----------
TOKEN_RATE = 1
TOKEN_CAPACITY = 5

token_buckets = defaultdict(lambda: {
    "tokens": TOKEN_CAPACITY,
    "last_refill": time.time()
})

def token_bucket(ip: str) -> bool:
    now = time.time()
    bucket = token_buckets[ip]

    elapsed = now - bucket["last_refill"]
    refill = elapsed * TOKEN_RATE

    bucket["tokens"] = min(
        TOKEN_CAPACITY,
        bucket["tokens"] + refill
    )
    bucket["last_refill"] = now

    if bucket["tokens"] < 1:
        return False

    bucket["tokens"] -= 1
    return True
