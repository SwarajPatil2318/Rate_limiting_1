import time
from collections import defaultdict, deque


WINDOW = 60 #Time window
SLIDING_LIMIT = 3 # Number of request in given tie
sliding_requests = defaultdict(deque) #ip address request time

def sliding_window(ip: str) -> bool:
    now = time.time() # reuest time
    window = sliding_requests[ip] 

    while window and window[0] <= now - WINDOW: # remove the request which are out of the window
        window.popleft()

    if len(window) >= SLIDING_LIMIT: # checks for the limit
        return False

    window.append(now) # puts in in queue if limit is not exceeded
    return True


LEAK_RATE = 1 #number request that can be processed in a sec it is the leaking part of the bucket
BUCKET_CAPACITY = 5 # number of request that can be stored during burst part

leaky_bucket = defaultdict(lambda: {
    "water": 0, # current load 
    "last_check": time.time() # last time bucket was checked
})

def leaky_bucket(ip: str) -> bool:
    now = time.time()
    bucket = leaky_bucket[ip]

    elapsed = now - bucket["last_check"]
    leaked = elapsed * LEAK_RATE # calculate leakage

    bucket["water"] = max(0, bucket["water"] - leaked)
    bucket["last_check"] = now # update time 

    if bucket["water"] >= BUCKET_CAPACITY: # checks for bucket capacity
        return False

    bucket["water"] += 1
    return True


TOKEN_RATE = 1 #Token added per sec
TOKEN_CAPACITY = 5 #Bucket Capcity

token_buckets = defaultdict(lambda: {
    "tokens": TOKEN_CAPACITY, #starts with bucket capacity 
    "last_refill": time.time() 
})

def token_bucket(ip: str) -> bool:
    now = time.time()
    bucket = token_buckets[ip]

    elapsed = now - bucket["last_refill"]
    refill = elapsed * TOKEN_RATE # fills token in token bucket according to time

    bucket["tokens"] = min(
        TOKEN_CAPACITY,
        bucket["tokens"] + refill # token bucket limit to never exceed
    )
    bucket["last_refill"] = now #update time

    if bucket["tokens"] < 1: #checks if token are available
        return False

    bucket["tokens"] -= 1 #consume one token per request
    return True
