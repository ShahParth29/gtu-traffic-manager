"""
GTU Result Fetcher
==================
Scrapes the GTU result portal for a given enrollment number.

NOTE: GTU's actual result page structure changes each semester.
      This module contains a working skeleton with a MOCK fallback 
      so you can develop and test the traffic management layer
      even when GTU's server is unreachable or the HTML structure
      has changed.

      To connect to the real GTU server:
        1. Open https://www.gtu.ac.in/result.aspx in your browser
        2. Submit your own enrollment number
        3. Inspect the form fields (hidden inputs, VIEWSTATE, etc.)
        4. Update _build_payload() with the correct field names
        5. Update _parse_result() to match the result table structure
"""

import asyncio
import httpx
from bs4 import BeautifulSoup
from app.core.config import settings


class GTUFetchError(Exception):
    pass


class CircuitBreaker:
    """
    Stops calling GTU's server if it's consistently failing.
    After `threshold` failures in a row, opens the circuit for `cooldown` seconds.
    """

    def __init__(self, threshold: int = 5, cooldown: int = 60):
        self.threshold = threshold
        self.cooldown = cooldown
        self._failures = 0
        self._opened_at: float = 0.0
        self.state = "closed"  # closed / open / half-open

    def record_success(self):
        self._failures = 0
        self.state = "closed"

    def record_failure(self):
        import time
        self._failures += 1
        if self._failures >= self.threshold:
            self.state = "open"
            self._opened_at = time.time()

    def is_open(self) -> bool:
        import time
        if self.state == "open":
            if time.time() - self._opened_at > self.cooldown:
                self.state = "half-open"
                return False
            return True
        return False

    def stats(self) -> dict:
        return {
            "state": self.state,
            "consecutive_failures": self._failures,
            "threshold": self.threshold,
            "cooldown_seconds": self.cooldown,
        }


circuit_breaker = CircuitBreaker(
    threshold=settings.CIRCUIT_BREAKER_THRESHOLD,
    cooldown=settings.CIRCUIT_BREAKER_COOLDOWN
)


async def fetch_result(enrollment: str) -> dict:
    """
    Main entry point. Fetches result for `enrollment` from GTU.
    Falls back to mock data in DEBUG mode if GTU is unreachable.
    """
    if circuit_breaker.is_open():
        raise GTUFetchError(
            "GTU server is currently unavailable (circuit breaker open). "
            "Please try again in a few minutes."
        )

    # In debug mode, simulate success/failure to inspect circuit breaker behavior
    if settings.DEBUG:
        if enrollment == "999999999999":
            circuit_breaker.record_failure()
            raise GTUFetchError("GTU server returned simulated internal error (500).")
        else:
            try:
                res = _mock_result(enrollment)
                circuit_breaker.record_success()
                return res
            except GTUFetchError:
                # Raise immediately without recording a downstream server failure
                raise

    try:
        result = await _fetch_from_gtu(enrollment)
        circuit_breaker.record_success()
        return result
    except GTUFetchError:
        circuit_breaker.record_failure()
        raise


async def _fetch_from_gtu(enrollment: str) -> dict:
    """
    Step 1: GET the GTU result page to capture hidden form fields (VIEWSTATE etc.)
    Step 2: POST the enrollment number and parse the result table.
    """
    result_url = f"{settings.GTU_BASE_URL}/result.aspx"

    async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
        # --- Step 1: Load the page ---
        try:
            get_resp = await client.get(result_url)
            get_resp.raise_for_status()
        except httpx.HTTPError as e:
            print(f"[FETCHER] Could not reach GTU server: {e}")
            raise GTUFetchError("Could not reach the GTU result server. Please try again later.")

        soup = BeautifulSoup(get_resp.text, "html.parser")
        payload = _build_payload(soup, enrollment)

        # --- Step 2: Submit form ---
        try:
            post_resp = await client.post(result_url, data=payload)
            post_resp.raise_for_status()
        except httpx.HTTPError as e:
            print(f"[FETCHER] GTU form submission failed: {e}")
            raise GTUFetchError("GTU result lookup failed due to an upstream error.")

        return _parse_result(post_resp.text, enrollment)


def _build_payload(soup: BeautifulSoup, enrollment: str) -> dict:
    """
    Extract hidden ASP.NET form fields and add the enrollment number.
    UPDATE THESE FIELD NAMES to match GTU's actual form.
    """
    payload = {}

    # Capture all hidden inputs (ASP.NET ViewState, EventValidation, etc.)
    for hidden in soup.select("input[type=hidden]"):
        name = hidden.get("name")
        value = hidden.get("value", "")
        if name:
            payload[name] = value

    # TODO: Replace these keys with actual field names from GTU's form
    payload["ctl00$ContentPlaceHolder1$txtEnrollmentNo"] = enrollment
    payload["ctl00$ContentPlaceHolder1$btnSearch"] = "Search"
    payload["__EVENTTARGET"] = ""
    payload["__EVENTARGUMENT"] = ""

    return payload


def _parse_result(html: str, enrollment: str) -> dict:
    """
    Parse the result HTML returned by GTU.
    UPDATE THIS to match the actual table/div structure GTU uses.
    """
    soup = BeautifulSoup(html, "html.parser")

    # Try to find a result table (common pattern on GTU result pages)
    table = soup.find("table", {"id": lambda x: x and "result" in x.lower()})
    if not table:
        table = soup.find("table", class_=lambda x: x and "result" in (x or "").lower())

    if not table:
        raise GTUFetchError(
            "Result not found. The enrollment number may be incorrect, "
            "or results may not be published yet."
        )

    rows = table.find_all("tr")
    data = {}
    for row in rows:
        cells = row.find_all(["td", "th"])
        if len(cells) >= 2:
            key = cells[0].get_text(strip=True)
            value = cells[1].get_text(strip=True)
            if key:
                data[key] = value

    return {
        "enrollment": enrollment,
        "source": "gtu_live",
        "data": data,
    }


def parse_html(html: str, enrollment: str) -> dict:
    """
    Public helper to parse raw GTU HTML (useful when you paste
    the real response into the system). Returns the parsed result
    structure identical to `_parse_result`.
    """
    # Reuse the same parsing logic and surface the same errors
    return _parse_result(html, enrollment)


_MOCK_STUDENTS_CACHE: dict[str, object] = {"mtime": None, "by_enrollment": {}}


def _load_mock_students() -> dict[str, dict]:
    """Load and index students.json in memory, refreshing only if the file changes."""
    import json
    from pathlib import Path

    data_file = Path(__file__).resolve().parents[2] / "data" / "students.json"
    if not data_file.exists():
        print(f"[FETCHER] Mock dataset not found at {data_file}")
        raise GTUFetchError("Result dataset is currently unavailable.")

    try:
        mtime = data_file.stat().st_mtime
        if _MOCK_STUDENTS_CACHE["mtime"] == mtime and _MOCK_STUDENTS_CACHE["by_enrollment"]:
            return _MOCK_STUDENTS_CACHE["by_enrollment"]  # type: ignore[return-value]

        with data_file.open("r", encoding="utf-8") as f:
            payload = json.load(f)
        students = payload.get("students", [])
        indexed: dict[str, dict] = {}
        for s in students:
            s_eno = str(
                s.get("enrollmentNo") or s.get("enrollment") or s.get("enrollment_no") or ""
            ).strip().upper()
            if s_eno:
                indexed[s_eno] = s
        _MOCK_STUDENTS_CACHE["mtime"] = mtime
        _MOCK_STUDENTS_CACHE["by_enrollment"] = indexed
        return indexed
    except GTUFetchError:
        raise
    except Exception as e:
        print(f"[FETCHER] Failed to read mock dataset: {e}")
        raise GTUFetchError("Failed to load result dataset.")


def _mock_result(enrollment: str) -> dict:
    """
    Load mock result from data/students.json if available.
    """
    students_by_eno = _load_mock_students()
    target = enrollment.strip().upper()
    student = students_by_eno.get(target)

    if not student:
        raise GTUFetchError(f"Enrollment {enrollment} not found in students.json database.")

    # Format to match the result schema
    subjects = []
    raw_subjects = student.get("subjects") or {}
    for key, value in raw_subjects.items():
        # Convert camelCase to Space separated title case
        name = ''.join(' ' + ch if ch.isupper() and idx else ch for idx, ch in enumerate(key)).strip().title()
        subjects.append({
            "code": str(key),
            "name": name,
            "marks": value,
            "grade": _grade(value)
        })

    return {
        "enrollment": enrollment,
        "source": "mock",
        "data": {
            "Student Name": student.get("name") or "",
            "Enrollment No": enrollment,
            "Semester": str(student.get("semester") or ""),
            "Branch": student.get("branch") or "",
            "Institute": student.get("institute") or "",
            "SGPA": str(student.get("spi") or ""),
            "Result": student.get("result") or "",
            "Subjects": subjects
        }
    }


def _grade(marks: int) -> str:
    if marks >= 90: return "O"
    if marks >= 80: return "A+"
    if marks >= 70: return "A"
    if marks >= 60: return "B+"
    if marks >= 50: return "B"
    if marks >= 40: return "C"
    return "F"
