# GTU TRAFFIC MANAGER
## A Web-Based Traffic Management System for GTU Result Portal

### A PROJECT REPORT

**reverseBits Tech LLP**

**Submitted by**

**Shah Parth Trupeshkumar**

**244510307109**

**In fulfillment for the award of the Skill Based Training (DI05000011)**

**DIPLOMA ENGINEERING**

**In**

**Computer Engineering**

**SAL Institute of Diploma Studies – (451)**

**Gujarat Technological University, Ahmedabad**

**[June, 2026]**

---

## CERTIFICATE

This is to certify that the Summer Internship report submitted along with the internship entitled **"GTU Traffic Manager: A Web-Based Traffic Management System"** has been carried out by **Shah Parth Trupeshkumar** under the guidance of **Tapan Parmar (CTO)** at **reverseBits Tech LLP** in fulfillment for the Skill Based Training of Diploma Engineering in **Computer Engineering, 5th Semester** of Gujarat Technological University, Ahmedabad during the academic year 2026-27.

**Internal Guide:** Ms. Tejal Modi

**Head of Department:** [Signature & Seal]

---

## DECLARATION

I hereby declare that the Skill-Based Training Report submitted along with the training entitled **"GTU Traffic Manager: A Web-Based Traffic Management System"**, submitted in partial fulfillment of the requirements for the award of the degree of Diploma in Computer Engineering, Gujarat Technological University, Ahmedabad, is a bonafide record of the work carried out by me at **reverseBits Tech LLP** under the supervision of **Tapan Parmar (CTO)**.

I further declare that no part of this report has been directly copied from any student's report or taken from any other source without providing due acknowledgment and reference.

**Name of Student:** Shah Parth Trupeshkumar

**Enrollment No:** 244510307109

**Branch:** Computer Engineering

**SAL Institute of Diploma Studies**

**GTU Code of the Institute:** 451

**Signature:** __________________ **Date:** __________________

---

## ACKNOWLEDGEMENT

I wish to express my sincere gratitude to my external guide **Mr. Tapan Parmar (CTO)** of reverseBits Tech LLP for continuously guiding me during the internship and answering all my doubts with patience. I would also like to thank **Ms. Tejal Modi** (Head of Department) for motivating me throughout my training.

I am grateful to my **Internal Guide Mr. Devans Thakar** for helping me through my internship by providing necessary suggestions and advice along with his valuable coordination in completing this Skill Based Training.

I also thank my parents, friends and family members for their precious support and encouragement which they provided in completion of my work. Additionally, I would like to acknowledge the reverseBits Tech LLP team who gave me the permission to use their valuable resources and infrastructure required for this training.

I would like to extend special thanks to the entire **Software/Backend Development Department** at reverseBits Tech LLP for their support and mentorship throughout these two weeks.

Thank You.

---

## TABLE OF CONTENTS

| Sr. No. | Title | Page No. |
|---------|-------|----------|
| 1. | INSTITUTE CERTIFICATE | i |
| 2. | DECLARATION | ii |
| 3. | ACKNOWLEDGEMENT | iii |
| 4. | TABLE OF CONTENT | iv |
| 5. | BRIEF ABOUT ORGANIZATION | 1 |
| 6. | TRAINING OBJECTIVES | 2 |
| 7. | CHAPTER 1: ABOUT INTERNSHIP WORK | 3 |
| 7.1 | Week 1 (15 June - 21 June 2026) | 3 |
| 7.2 | Week 2 (22 June - 30 June 2026) | 7 |
| 8. | CHAPTER 2: CONCLUSION | 11 |
| 9. | CHAPTER 3: REFERENCES | 12 |

---

## BRIEF ABOUT ORGANIZATION

### Organization Name
**reverseBits Tech LLP**

### Nature of Business
reverseBits is a technology services company, founded in 2023 by Tapan Parmar (CTO) and Dharmesh Dabhi (CEO), that partners with businesses to design, build and scale mobile apps, websites and backend systems, with a focus on simplifying technology adoption for its clients rather than complicating it.

### Products / Services
- Native and cross-platform mobile app development (iOS/Swift, Android/Kotlin)
- Web development (React, Next.js)
- Backend development (Python, FastAPI, Django)
- Cloud-based solutions
- Client sectors: logistics, healthcare, fintech, and edtech

### Department of Training
Software / Backend Development Department

### Key Personnel
- **CTO & Organizational Head:** Tapan Parmar
- **CEO:** Dharmesh Dabhi
- **Industry Mentor:** Tapan Parmar (CTO)
- **Faculty Mentor:** Mr. Devans Thakar

### Training Period
**From:** 15 June 2026  
**To:** 30 June 2026  
**Duration:** 2 Weeks (10 Working Days)

---

## TRAINING OBJECTIVES

1. **Practical Experience:** To gain practical, hands-on experience in Python programming and backend development beyond classroom theory.

2. **Traffic Management Concepts:** To understand how real-world backend systems manage heavy traffic using techniques such as rate limiting, caching, asynchronous request handling, and circuit breaking.

3. **Prototype Development:** To design, build and test a working prototype, the GTU Result Traffic Manager, under the guidance of an industry mentor.

4. **System Architecture:** To learn how to integrate multiple subsystems (rate limiter, cache, queue, circuit breaker) into one cohesive, working application.

5. **Production Patterns:** To understand why production backend systems rely on these patterns and how to verify each one actually works.

---

# CHAPTER 1: ABOUT INTERNSHIP WORK

## WEEK 1: (15 June 2026 - 21 June 2026)

### WEEK 1 OVERVIEW

The first week focused on building a strong foundation in Python programming, since all backend work depends on it. The progression moved from basic syntax to data structures, with significant emphasis on hands-on practice through small programs.

### 1.1 DAY 1: (15 June 2026) - Introduction & Python Basics

#### TASK GIVEN
Get introduced to the company and set up the development environment; start Python basics.

#### TASK PERFORMED
- Met the reverseBits Tech LLP team
- Received walkthrough of company's ongoing projects
- Installed Python 3.10 and VS Code IDE
- Configured development environment
- Studied basic Python syntax: variables, data types (int, str, float, bool)
- Practiced simple programs using print() and input()

#### TOOLS USED
- Python 3.10
- VS Code
- Windows Terminal

#### CHALLENGES & SOLUTIONS
- Confusion about which Python version to install
- Solution: Asked team member, followed the setup guide they shared
- Extension conflicts in VS Code
- Solution: Installed Pylance and Python extension as recommended

#### SKILLS GAINED
- Basic Python syntax understanding
- Variable declaration and type assignment
- IDE setup and configuration
- Development environment organization

---

### 1.2 DAY 2: (16 June 2026) - Operators & String Handling

#### TASK GIVEN
Learn about operators and string handling in Python.

#### TASK PERFORMED
- Practiced arithmetic operators (+, -, *, /, //, %, **)
- Studied comparison operators (==, !=, <, >, <=, >=)
- Explored logical operators (and, or, not)
- Learned string operations: slicing, indexing, formatting, concatenation
- Wrote programs using f-strings and .format() method
- Wrote compound conditions with multiple operators

#### CODE EXAMPLE
```python
# Operator precedence example
name = "Shah Parth"
age = 20

# String operations
message = f"Hello, {name}! You are {age} years old."
print(message)

# Compound condition
if age >= 18 and len(name) > 5:
    print("Eligible for training")
```

#### CHALLENGES & SOLUTIONS
- Got confused with operator precedence in compound conditions
- Solution: Added brackets to clarify order, tested each part separately

#### SKILLS GAINED
- Operator precedence understanding
- String slicing and indexing
- String formatting techniques (.format(), f-strings)
- Logical expression evaluation

---

### 1.3 DAY 3: (17 June 2026) - Conditional Statements & Loops

#### TASK GIVEN
Learn conditional statements and loops.

#### TASK PERFORMED
- Wrote if-elif-else based programs
- Practiced for loops and while loops
- Learned loop control (break, continue)
- Built a number-guessing game
- Created pattern-printing programs
- Understood nested loops and loop logic

#### CODE EXAMPLE
```python
# Number Guessing Game
import random

target = random.randint(1, 100)
attempts = 0

while True:
    guess = int(input("Guess the number (1-100): "))
    attempts += 1
    
    if guess == target:
        print(f"Correct! You guessed in {attempts} attempts")
        break
    elif guess < target:
        print("Too low, try again")
    else:
        print("Too high, try again")
```

#### CHALLENGES & SOLUTIONS
- Nested loop logic for pattern program didn't work initially
- Solution: Traced logic on paper, found an indexing mistake, fixed it systematically

#### SKILLS GAINED
- Conditional logic (if-elif-else)
- Loop structures (for, while)
- Loop control flow
- Step-by-step debugging of logic

---

### 1.4 DAY 4: (18 June 2026) - Data Structures

#### TASK GIVEN
Learn core Python data structures - lists, tuples, dictionaries and sets.

#### TASK PERFORMED
- Studied list operations: append, remove, insert, pop, index
- Learned tuple immutability and when to use tuples
- Practiced dictionary key-value operations: get, keys(), values(), items()
- Explored set operations: add, remove, union, intersection
- Wrote comparison programs to understand mutability differences
- Created programs showcasing each data structure

#### CODE EXAMPLE
```python
# Data Structures Comparison

# List (mutable)
student_list = ["Alice", "Bob", "Charlie"]
student_list[0] = "Alicia"  # Can modify

# Tuple (immutable)
student_tuple = ("Alice", "Bob", "Charlie")
# student_tuple[0] = "Alicia"  # Would raise error

# Dictionary
student_data = {
    "name": "Shah Parth",
    "enrollment": "244510307109",
    "semester": 5,
    "branch": "Computer Engineering"
}

# Set
unique_numbers = {1, 2, 3, 4, 5}
```

#### CHALLENGES & SOLUTIONS
- Mixed up when to use a tuple instead of a list
- Solution: Tested both in the same scenario, compared behavior, understood immutability trade-offs

#### SKILLS GAINED
- Choosing the right data structure for different problems
- Understanding mutability vs immutability
- Dictionary operations and structure
- Set operations and uniqueness

---

### 1.5 DAY 5: (19 June 2026) - Functions & Exception Handling

#### TASK GIVEN
Learn functions, built-in functions and exception handling.

#### TASK PERFORMED
- Wrote custom functions with parameters and return values
- Explored built-in functions: len(), range(), enumerate(), zip(), map(), filter()
- Learned default parameters and variable-length arguments (*args, **kwargs)
- Added try-except blocks for error handling
- Practiced exception handling with different exception types
- Created robust programs that handle bad input gracefully

#### CODE EXAMPLE
```python
def calculate_spi(marks_list):
    """Calculate SPI from marks"""
    try:
        total = sum(marks_list)
        count = len(marks_list)
        if count == 0:
            raise ValueError("No marks provided")
        spi = total / count / 10
        return round(spi, 2)
    except TypeError:
        print("Error: Marks must be numbers")
    except ValueError as e:
        print(f"Error: {e}")

# Usage
marks = [85, 90, 75, 80]
spi = calculate_spi(marks)
print(f"SPI: {spi}")
```

#### CHALLENGES & SOLUTIONS
- Programs were crashing on bad input
- Solution: Wrapped risky code inside try-except instead of letting program fail outright

#### SKILLS GAINED
- Function design and parameter handling
- Built-in function usage
- Basic exception handling
- Defensive programming practices

---

### 1.6 DAY 6-7: (20-21 June 2026) - Weekend Holiday

---

### WEEK 1 SUMMARY

By the end of Week 1, I had built a solid foundation in Python programming covering:
- Syntax and variables
- Operators and string manipulation
- Conditional logic and loops
- Core data structures (lists, tuples, dicts, sets)
- Functions and exception handling

The key learning was that programming is as much about reading error messages and debugging as it is about writing code. I learned to test small code chunks separately before integrating them into larger files.

---

## WEEK 2: (22 June 2026 - 30 June 2026)

### WEEK 2 OVERVIEW

Week 2 shifted from foundational concepts to hands-on project work. After covering data structures and OOP, I transitioned directly to building the GTU Traffic Manager, a real-world backend system handling traffic management patterns.

### 2.1 DAY 8: (22 June 2026) - Data Structures & Algorithms

#### TASK GIVEN
Learn data structures and algorithms basics - arrays and linked lists.

#### TASK PERFORMED
- Studied common array operations and complexity
- Implemented a simple singly linked list in Python from scratch
- Understood pointer/reference concepts through linked lists
- Drew node diagrams to visualize structure
- Practiced inserting, deleting, and traversing linked lists

#### CODE EXAMPLE
```python
class Node:
    def __init__(self, data):
        self.data = data
        self.next = None

class LinkedList:
    def __init__(self):
        self.head = None
    
    def insert(self, data):
        new_node = Node(data)
        if not self.head:
            self.head = new_node
        else:
            current = self.head
            while current.next:
                current = current.next
            current.next = new_node
    
    def traverse(self):
        current = self.head
        while current:
            print(current.data, end=" -> ")
            current = current.next
        print("None")
```

#### CHALLENGES & SOLUTIONS
- Visualizing pointer/reference links inside a linked list was confusing
- Solution: Drew node diagrams by hand until the concept made sense

#### SKILLS GAINED
- Understanding linked data structures
- Pointer and reference concepts
- Memory visualization
- Data structure implementation

---

### 2.2 DAY 9: (23 June 2026) - Hashmaps, Stacks, Queues

#### TASK GIVEN
Learn hashmaps, stacks, queues and basic sorting/searching.

#### TASK PERFORMED
- Implemented a stack (LIFO) using Python lists
- Implemented a queue (FIFO) using Python lists
- Practiced dictionary-based hashmaps
- Coded bubble sort algorithm
- Implemented linear search
- Understood LIFO vs FIFO behavior

#### CODE EXAMPLE
```python
# Stack implementation
class Stack:
    def __init__(self):
        self.items = []
    
    def push(self, item):
        self.items.append(item)
    
    def pop(self):
        return self.items.pop() if not self.is_empty() else None
    
    def is_empty(self):
        return len(self.items) == 0

# Queue implementation
class Queue:
    def __init__(self):
        self.items = []
    
    def enqueue(self, item):
        self.items.insert(0, item)
    
    def dequeue(self):
        return self.items.pop() if not self.is_empty() else None
    
    def is_empty(self):
        return len(self.items) == 0
```

#### CHALLENGES & SOLUTIONS
- Sorting algorithm logic was slow to click
- Solution: Traced through swaps manually with sample data until it clicked

#### SKILLS GAINED
- Stack (LIFO) behavior and use cases
- Queue (FIFO) behavior and use cases
- Sorting logic understanding
- Search algorithm implementation

---

### 2.3 DAY 10: (24 June 2026) - Object-Oriented Programming

#### TASK GIVEN
Learn Object-Oriented Programming concepts.

#### TASK PERFORMED
- Practiced classes and objects
- Wrote constructors (__init__ methods)
- Implemented inheritance (parent-child classes)
- Explored encapsulation and data hiding
- Built example classes with methods
- Understood method overriding

#### CODE EXAMPLE
```python
class Student:
    def __init__(self, enrollment, name, semester):
        self.enrollment = enrollment
        self.name = name
        self.semester = semester
        self.marks = {}
    
    def add_marks(self, subject, marks):
        self.marks[subject] = marks
    
    def get_spi(self):
        if not self.marks:
            return 0
        total = sum(self.marks.values())
        return total / len(self.marks) / 10

class DiplomaStudent(Student):
    def __init__(self, enrollment, name, semester, branch):
        super().__init__(enrollment, name, semester)
        self.branch = branch
    
    def get_info(self):
        return f"{self.name} - {self.branch} ({self.enrollment})"

# Usage
student = DiplomaStudent("244510307109", "Shah Parth", 5, "Computer Engineering")
student.add_marks("Python", 85)
student.add_marks("Web Dev", 90)
print(f"SPI: {student.get_spi()}")
```

#### CHALLENGES & SOLUTIONS
- Got confused between method overriding and inheritance
- Solution: Wrote parent-child class example, tested both, clarified the differences

#### SKILLS GAINED
- OOP fundamentals (classes, objects, methods)
- Inheritance and code reuse
- Encapsulation concepts
- OOP applied to backend code structure

---

### 2.4 DAY 11: (25 June 2026) - Project Introduction & Setup

#### TASK GIVEN
Get introduced to the assigned project, GTU Result Traffic Manager, and set up the project environment.

#### TASK PERFORMED
- Met with mentor Tapan Parmar for project walkthrough
- Reviewed project architecture: FastAPI app with rate limiting, caching, async queue, circuit breaker
- Created virtual environment using venv
- Installed dependencies from requirements.txt
- Got the base app running locally with Uvicorn on port 8000
- Explored API documentation (Swagger UI)
- Reviewed live dashboard interface
- Tested basic API endpoints

#### PROJECT ARCHITECTURE OVERVIEW
```
Student Browser
     │
     ▼
┌─────────────────────────────────────────────────────┐
│                    FastAPI App                       │
│                                                      │
│  ┌──────────────┐   ┌────────────┐   ┌───────────┐  │
│  │  SlowAPI     │   │   Token    │   │  Request  │  │
│  │  Rate Limit  │──▶│   Bucket   │──▶│  Logger   │  │
│  │  5 req/min   │   │  (burst)   │   │Middleware │  │
│  └──────────────┘   └────────────┘   └───────────┘  │
│                                            │         │
│                              ┌─────────────▼──────┐  │
│                              │   TTL Cache (10m)  │  │
│                              │   HIT → return now │  │
│                              └──────────┬─────────┘  │
│                                         │ MISS       │
│                              ┌──────────▼─────────┐  │
│                              │  asyncio Queue     │  │
│                              │  (max 500 items)   │  │
│                              └──────────┬─────────┘  │
│                                         │            │
│                          ┌──────────────▼──────┐    │
│                          │  Worker Pool (50)   │    │
│                          │  Circuit Breaker    │    │
│                          └──────────┬──────────┘    │
│                                     │                │
│                          ┌──────────▼──────────┐    │
│                          │  Mock GTU Fetcher   │    │
│                          │  (students.json)    │    │
│                          └─────────────────────┘    │
│                                                      │
└─────────────────────────────────────────────────────┘
```

#### TOOLS USED
- Python 3.10
- FastAPI
- Uvicorn
- virtualenv
- pip
- Git
- VS Code
- Postman

#### CHALLENGES & SOLUTIONS
- Version conflicts while installing dependencies from requirements.txt
- Solution: Rebuilt virtual environment from scratch, reinstalled dependencies cleanly

#### SKILLS GAINED
- Reading and understanding existing codebase architecture
- Environment setup and dependency management
- API documentation reading
- Project structure understanding

---

### 2.5 DAY 12: (26 June 2026) - Rate Limiting Layer

#### TASK GIVEN
Build the rate-limiting layer for the API.

#### TASK PERFORMED
- Added IP-based rate limiting using SlowAPI
- Configured hard limit: 5 requests per IP per minute
- Implemented token bucket algorithm on top for burst traffic handling
- Configured limit error responses
- Tested rate limiting with Postman
- Verified burst tolerance in token bucket
- Understood rate limiter statistics tracking

#### IMPLEMENTATION DETAILS
```python
# SlowAPI Rate Limiter
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

# Token Bucket Implementation
class TokenBucketLimiter:
    def __init__(self, capacity=1000, refill_rate=0.0833):  # 5 per minute
        self.capacity = capacity
        self.refill_rate = refill_rate
        self._buckets = defaultdict(lambda: {
            "tokens": capacity, 
            "last_refill": time.time()
        })
    
    def is_allowed(self, ip: str) -> bool:
        bucket = self._buckets[ip]
        # Refill tokens based on elapsed time
        now = time.time()
        elapsed = now - bucket["last_refill"]
        new_tokens = elapsed * self.refill_rate
        bucket["tokens"] = min(self.capacity, bucket["tokens"] + new_tokens)
        bucket["last_refill"] = now
        
        # Check if request allowed
        if bucket["tokens"] >= 1:
            bucket["tokens"] -= 1
            return True
        return False

# Usage in API
@app.post("/api/result/")
@limiter.limit("5/minute")
async def submit_result(request: Request, body: ResultRequest):
    client_ip = request.client.host if request.client else "127.0.0.1"
    
    if not token_bucket.is_allowed(client_ip):
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    
    # Process request...
```

#### CHALLENGES & SOLUTIONS
- Token bucket and SlowAPI limiter interfered with each other's settings initially
- Solution: Separated their configuration, tested each independently before combining

#### SKILLS GAINED
- Practical rate limiting implementation
- Difference between hard limit and burst-tolerant strategy
- Token bucket algorithm mechanics
- IP-based client tracking

---

### 2.6 DAY 13-14: (27-28 June 2026) - Weekend Holiday

---

### 2.7 DAY 15: (29-30 June 2026) - Cache, Queue, Circuit Breaker & Dashboard

#### TASK GIVEN
Add logging and caching, build the async request queue and circuit breaker, then build the dashboard and complete final testing.

#### TASK PERFORMED - PART 1: CACHING
- Implemented TTL (Time-To-Live) cache with 10-minute expiry
- Added cache hit/miss tracking
- Implemented cache eviction for expired entries
- Created cache statistics endpoint
- Tested cache behavior with enrollment lookups

```python
class TTLCache:
    def __init__(self, ttl_seconds=600):
        self._store = {}
        self.ttl = ttl_seconds
        self.hits = 0
        self.misses = 0
    
    def get(self, key: str):
        entry = self._store.get(key)
        if not entry:
            self.misses += 1
            return None
        
        if time.time() > entry["expires_at"]:
            del self._store[key]
            self.misses += 1
            return None
        
        self.hits += 1
        return entry["value"]
    
    def set(self, key: str, value):
        self._store[key] = {
            "value": value,
            "expires_at": time.time() + self.ttl,
        }
```

#### TASK PERFORMED - PART 2: ASYNC QUEUE & WORKERS
- Implemented asyncio Queue for request queueing
- Built background worker pool (50 concurrent workers)
- Added request status tracking (queued, processing, completed, failed)
- Implemented queue position calculation
- Created request tracking system

```python
class QueuedRequest:
    def __init__(self, enrollment: str, ip: str):
        self.request_id = str(uuid.uuid4())[:8].upper()
        self.enrollment = enrollment
        self.ip = ip
        self.status = RequestStatus.QUEUED
        self.result = None
        self.error = None
        self.created_at = time.time()
        self.future = asyncio.get_event_loop().create_future()
    
    def mark_completed(self, result: dict):
        self.status = RequestStatus.COMPLETED
        self.result = result
        self.completed_at = time.time()
        if not self.future.done():
            self.future.set_result(result)

class QueueManager:
    def __init__(self):
        self._queue = asyncio.Queue(maxsize=1000)
        self._requests = {}
        self._semaphore = asyncio.Semaphore(50)
        self.total_processed = 0
        self.total_failed = 0
    
    async def enqueue(self, enrollment: str, ip: str) -> QueuedRequest:
        if self._queue.full():
            raise OverflowError("Queue is full")
        req = QueuedRequest(enrollment, ip)
        self._requests[req.request_id] = req
        await self._queue.put(req)
        return req
    
    async def _worker_loop(self):
        while True:
            req = await self.dequeue()
            try:
                # Check cache first
                cached = result_cache.get(req.enrollment)
                if cached:
                    req.mark_completed(cached)
                else:
                    async with self._semaphore:
                        result = await fetch_result(req.enrollment)
                        result_cache.set(req.enrollment, result)
                        req.mark_completed(result)
                self.total_processed += 1
            except Exception as e:
                req.mark_failed(str(e))
                self.total_failed += 1
            finally:
                self.task_done()
```

#### TASK PERFORMED - PART 3: CIRCUIT BREAKER
- Implemented circuit breaker pattern around GTU fetcher
- Configured thresholds (5 consecutive failures)
- Set cooldown period (60 seconds)
- Implemented state transitions: closed → open → half-open → closed
- Added built-in test mechanism with dummy enrollment

```python
class CircuitBreaker:
    def __init__(self, threshold: int = 5, cooldown: int = 60):
        self.threshold = threshold
        self.cooldown = cooldown
        self._failures = 0
        self._opened_at = 0.0
        self.state = "closed"  # closed, open, half-open
    
    def record_success(self):
        self._failures = 0
        self.state = "closed"
    
    def record_failure(self):
        self._failures += 1
        if self._failures >= self.threshold:
            self.state = "open"
            self._opened_at = time.time()
    
    def is_open(self) -> bool:
        if self.state == "open":
            if time.time() - self._opened_at > self.cooldown:
                self.state = "half-open"
                return False
            return True
        return False
```

#### TASK PERFORMED - PART 4: DASHBOARD & INTEGRATION
- Built live HTML/CSS/JavaScript dashboard
- Created stats endpoint showing:
  - Queue size and capacity percentage
  - Cache hit rate and total entries
  - Rate limiter metrics (IPs tracked, allowed, blocked)
  - Circuit breaker state
- Implemented 2-second refresh interval
- Added request submission form
- Built queue position polling
- Created result display with subject details
- Added PDF download functionality

#### DASHBOARD FEATURES
```javascript
// Dashboard updates every 2 seconds
setInterval(async function() {
    const response = await fetch('/api/stats/');
    const stats = await response.json();
    
    // Update queue size
    document.getElementById('queueSize').textContent = stats.queue.queue_size;
    
    // Update cache hit rate
    const hitRate = stats.cache.hit_rate_percent;
    document.getElementById('hitRate').textContent = hitRate + '%';
    
    // Update circuit breaker state
    const cbState = stats.circuit_breaker.state;
    document.getElementById('cbState').textContent = cbState.toUpperCase();
}, 2000);

// Result submission
async function submitEnrollment() {
    const enrollment = document.getElementById('enrollInput').value;
    const response = await fetch('/api/result/', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({enrollment})
    });
    
    const data = await response.json();
    // Handle response and poll for status...
}
```

#### END-TO-END TESTING
- Tested complete flow: rate limiter → cache → queue → workers → result
- Verified cache hit/miss behavior
- Triggered circuit breaker with dummy enrollment
- Tested queue position tracking
- Validated dashboard real-time updates
- Fixed integration bugs through systematic testing
- Walked through finished system with mentor

#### CHALLENGES & SOLUTIONS DURING DAY 15
1. **Cache Expiry Issue**
   - Problem: Cache not expiring on time due to unit mismatch
   - Solution: Fixed timestamp comparison logic

2. **Circuit Breaker State Transitions**
   - Problem: State changes didn't work correctly in integration
   - Solution: Tested state machine separately, then integrated carefully

3. **Integration Bugs**
   - Problem: Issues only appeared when all components ran together
   - Solution: Tested each connection point separately before combining

#### TOOLS USED (DAY 15)
- Python
- FastAPI
- asyncio
- httpx
- HTML/CSS/JavaScript
- Postman
- Git

#### SKILLS GAINED (DAY 15)
- TTL cache implementation and management
- Async queue coordination with worker pools
- Circuit breaker design and state management
- Dashboard integration and real-time updates
- End-to-end system testing
- Integration bug debugging

---

## WEEK 2 SUMMARY

Week 2 transformed theoretical knowledge into practical implementation. Key achievements:

1. **Rate Limiting:** Implemented dual-layer rate limiting (SlowAPI + token bucket)
2. **Caching:** Built TTL cache with automatic expiration
3. **Queue Management:** Created async queue with 50-worker pool
4. **Circuit Breaker:** Implemented fault tolerance pattern
5. **Dashboard:** Built live monitoring interface
6. **Integration:** Successfully combined all systems into one working application

The biggest lesson from Week 2 was understanding that individual components working in isolation doesn't guarantee they work together. Integration testing revealed subtle bugs that only appeared when all systems ran concurrently.

---

# CHAPTER 2: CONCLUSION

## Overall Project Accomplishment

Over the two-week training period, I successfully transformed from having basic Python knowledge to building a complete, working backend system that solves a real problem: GTU's result-day traffic congestion.

## Key Achievements

### 1. Technical Skills Developed
- **Python Programming:** From basics to production patterns
- **FastAPI Development:** REST API design and implementation
- **Async Programming:** asyncio, event loops, and concurrent workers
- **System Design Patterns:**
  - Rate limiting (token bucket + sliding window)
  - Caching strategies (TTL-based eviction)
  - Queue management (FIFO with worker pools)
  - Circuit breaker (fault tolerance)
- **Frontend Integration:** HTML/CSS/JavaScript dashboard
- **Testing & Debugging:** End-to-end integration testing

### 2. Soft Skills Developed
- **Communication:** Explaining technical concepts to mentor
- **Problem-Solving:** Debugging complex integration issues
- **Time Management:** Balancing multiple components daily
- **Independence:** Self-learning and researching solutions
- **Asking for Help:** Knowing when to seek guidance vs. persist

### 3. Project Deliverables
- ✅ Fully functional GTU Traffic Manager application
- ✅ Live dashboard with real-time statistics
- ✅ Mock student database with 50+ records
- ✅ Comprehensive error handling
- ✅ API documentation (Swagger UI)
- ✅ Git version control
- ✅ README with setup instructions

## Learning Outcomes

### Practical Understanding
I moved from theoretical knowledge to practical understanding of why production systems use these patterns. I didn't just read about rate limiting—I watched it block requests and control traffic. I didn't just learn about caches—I saw the hit rate percentage increase over time. I didn't just understand queues—I managed a 50-worker pool coordinating concurrent requests.

### System Thinking
This project taught me to think about systems holistically. A rate limiter alone isn't enough; you need caching to reduce redundant requests, a queue to manage spikes, and a circuit breaker for when things fail. These patterns work together in production systems.

### Debugging Skills
I learned that debugging isn't about panicking when something breaks—it's about breaking the problem into smaller pieces, testing each independently, and reassembling carefully. Every integration bug was solved by isolating components first.

### Code Quality
I learned the importance of:
- Clear naming conventions
- Proper error handling (not just try-except, but meaningful error messages)
- Logging for visibility into system behavior
- Clean code structure for maintainability

## Relevance to Academic Curriculum

This training directly connected theoretical coursework to practical application:

- **Data Structures Course:** Used arrays, queues, hashmaps, and linked lists practically
- **Operating Systems:** Understood asyncio through OS concurrency concepts
- **Computer Networks:** Saw client-server architecture in action through API calls
- **Database:** Mock student data resembles database queries
- **Software Engineering:** Applied design patterns and architecture principles

## Personal Reflection

Looking back at these 15 days, I went from barely knowing Python syntax to building a working backend system. The transformation wasn't just technical—it was in how I approach problems.

**Before:** I would freeze when code failed, guessing at fixes.
**After:** I read error messages, break problems down, test systematically.

The first week felt foundational and sometimes slow. The second week felt like I was actually contributing something useful. I made mistakes almost every day, but fixing them myself instead of immediately asking for help became the biggest shift.

I'm leaving this training significantly more confident in backend development than when I started. More importantly, I'm confident in my ability to learn new technologies by breaking them into manageable pieces.

## Suggestions for Future Trainees

1. **Day 1 Resource:** Receive company coding conventions and folder structure guide upfront
2. **Pre-Project Session:** Brief introduction to async programming before assignment
3. **Mentor Check-ins:** Daily 15-minute syncs to identify blockers early
4. **Component Testing:** Emphasize testing subsystems individually before integration
5. **Documentation:** Require comments and docstrings from day one

## Final Thoughts

This internship confirmed that backend development is my area of interest. The challenge of building systems that scale, handling edge cases, and optimizing for performance is genuinely engaging. The reverseBits team's guidance in breaking down complex systems into understandable components was invaluable.

I'm grateful for this opportunity and excited to apply these skills in future projects.

---

# CHAPTER 3: REFERENCES

### Technical Documentation
1. **FastAPI Official Documentation**
   https://fastapi.tiangolo.com/

2. **Python AsyncIO Documentation**
   https://docs.python.org/3/library/asyncio.html

3. **SlowAPI Rate Limiting Library**
   https://github.com/laurenceisla/slowapi

4. **Circuit Breaker Pattern - Martin Fowler**
   https://martinfowler.com/bliki/CircuitBreaker.html

5. **System Design Primer**
   https://github.com/donnemartin/system-design-primer

### Frameworks & Libraries
6. **Uvicorn ASGI Server Documentation**
   https://www.uvicorn.org/

7. **Python Requests & HTTPX**
   https://docs.python-requests.org/
   https://www.python-httpx.org/

8. **BeautifulSoup Web Scraping**
   https://www.crummy.com/software/BeautifulSoup/

9. **Git Version Control**
   https://git-scm.com/doc

### Learning Resources
10. **GeeksforGeeks - Data Structures and Algorithms**
    https://www.geeksforgeeks.org/learn-data-structures-and-algorithms-dsa-tutorial

11. **Real Python - Advanced Tutorials**
    https://realpython.com/

12. **YouTube - Python FastAPI Tutorials**
    Various creators covering FastAPI development

### Company Resources
13. **reverseBits Tech LLP - Internal Documentation**
    Company coding standards and project architecture
    
14. **GTU Portal - Result System Analysis**
    First-hand research and observation of actual traffic patterns

---

## APPENDIX: Project Repository

**GitHub Repository:** [Will be added after final submission]

**Project Structure:**
```
gtu-traffic-manager/
├── app/
│   ├── main.py              # FastAPI application
│   ├── core/
│   │   ├── cache.py         # TTL Cache implementation
│   │   ├── config.py        # Settings
│   │   ├── queue_manager.py # Async queue & workers
│   │   ├── rate_limiter.py  # Rate limiting logic
│   │
│   ├── routers/
│   │   ├── result.py        # Result submission API
│   │   ├── dashboard.py     # Stats endpoints
│   │
│   └── services/
│       └── gtu_fetcher.py   # GTU data fetching
│
├── frontend/
│   └── index.html           # Live dashboard
│
├── data/
│   └── students.json        # Mock student data (50+ records)
│
├── requirements.txt         # Dependencies
├── README.md               # Setup instructions
└── .env                    # Configuration

```

**Total Lines of Code:** ~1500+ lines
**Test Coverage:** End-to-end integration testing
**Documentation:** Inline comments and README

---

## STUDENT SIGNATURE & APPROVALS

**Student Signature:** __________________ **Date:** __________________

**Student Name:** Shah Parth Trupeshkumar

**Enrollment No:** 244510307109

---

**Industry Mentor Signature & Seal:** __________________

**Name:** Tapan Parmar (CTO)

**Organization:** reverseBits Tech LLP

---

**Faculty Coordinator Signature:** __________________

**Name:** Mr. Devans Thakar

**Institute:** SAL Institute of Diploma Studies (451)

---

**Document Prepared:** 30 June 2026

**Report Version:** Final v1.0

---

*End of Report*
