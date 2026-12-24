import os
import re
import time
from functools import lru_cache

import httpx


JUDGE0_URL = os.getenv("JUDGE0_URL", "https://ce.judge0.com").rstrip("/")
HTTP_TIMEOUT = 90
POLL_INTERVAL = 0.5
LANGUAGE_TIME_MULTIPLIERS = {"cpp": 1, "python": 5}
client = httpx.Client(timeout=HTTP_TIMEOUT)


class JudgeError(Exception):
    pass


def service_error_message(error):
    if isinstance(error, httpx.HTTPStatusError):
        status = error.response.status_code
        if status == 429:
            return "Judge service rate limit reached. Please try again later."
        if status >= 500:
            return "Judge service is temporarily unavailable. Please try again later."
        return f"Judge service returned HTTP {status}. Please contact the administrator."
    if isinstance(error, httpx.TimeoutException):
        return "Judge service timed out. Please try again later."
    return "Could not connect to the judge service"


@lru_cache(maxsize=1)
def get_languages():
    response = client.get(f"{JUDGE0_URL}/languages")
    response.raise_for_status()
    return response.json()


def get_language_id(language):
    languages = get_languages()
    if language == "python":
        candidates = [
            item for item in languages
            if re.search(r"\bpython\s*\(?\s*3\b", item.get("name", "").lower())
        ]
    elif language == "cpp":
        candidates = [item for item in languages if item.get("name", "").startswith("C++")]
    else:
        raise ValueError("Language must be 'python' or 'cpp'")

    if not candidates:
        raise JudgeError(f"Judge0 does not currently provide a {language} compiler")
    return candidates[0]["id"]


def normalize_output(output):
    output = (output or "").replace("\r\n", "\n").replace("\r", "\n")
    return "\n".join(line.rstrip() for line in output.split("\n")).strip()


def _wait_for_result(data):
    deadline = time.monotonic() + HTTP_TIMEOUT
    while data.get("status", {}).get("id") in (None, 1, 2) and data.get("token"):
        if time.monotonic() >= deadline:
            raise JudgeError("Judge0 took too long to finish the submission")
        time.sleep(POLL_INTERVAL)
        response = client.get(
            f"{JUDGE0_URL}/submissions/{data['token']}",
            params={"base64_encoded": "false", "fields": "*"},
        )
        response.raise_for_status()
        data = response.json()
    return data


def run(language, code, stdin="", time_limit_seconds=1.5):
    if language not in ("python", "cpp"):
        raise ValueError("Language must be 'python' or 'cpp'")
    if not isinstance(code, str) or not code.strip():
        raise ValueError("Code cannot be empty")
    if not isinstance(stdin, str):
        raise ValueError("stdin must be a string")
    if not 0.1 <= float(time_limit_seconds) <= 3:
        raise ValueError("Base time limit must be between 0.1 and 3 seconds")

    effective_time_limit = (
        float(time_limit_seconds) * LANGUAGE_TIME_MULTIPLIERS[language]
    )

    payload = {
        "language_id": get_language_id(language),
        "source_code": code,
        "stdin": stdin,
        "cpu_time_limit": effective_time_limit,
        # Apply the same cap to wall time so sleeping programs cannot evade the limit.
        "wall_time_limit": effective_time_limit,
        "cpu_extra_time": 0,
        "enable_network": False,
    }
    response = client.post(
        f"{JUDGE0_URL}/submissions",
        params={"base64_encoded": "false", "wait": "true"},
        json=payload,
    )
    response.raise_for_status()
    data = _wait_for_result(response.json())
    status = data.get("status", {})
    status_id = status.get("id")
    stdout = data.get("stdout") or ""
    stderr = data.get("stderr") or ""
    compile_output = data.get("compile_output") or ""

    verdict_by_status = {
        3: "Executed",
        4: "Wrong Answer",
        5: "Time Limit Exceeded",
        6: "Compilation Error",
        7: "Runtime Error",
        8: "Judge Error",
        9: "Runtime Error",
        10: "Runtime Error",
        11: "Runtime Error",
        12: "Runtime Error",
        13: "Judge Error",
        14: "Judge Error",
    }
    verdict = verdict_by_status.get(status_id, "Judge Error")
    return {
        "verdict": verdict,
        "stdout": stdout,
        "stderr": stderr or compile_output or data.get("message") or "",
        "time": data.get("time"),
        "memory": data.get("memory"),
        "status_description": status.get("description", ""),
    }


def judge(language, code, tests, time_limit_seconds=1.5):
    if language not in LANGUAGE_TIME_MULTIPLIERS:
        raise ValueError("Language must be 'python' or 'cpp'")
    if not isinstance(tests, list) or not tests:
        raise ValueError("Provide at least one test")

    results = []
    for index, test in enumerate(tests, start=1):
        if not isinstance(test, dict):
            raise ValueError("Each test must be a dictionary")
        test_input = test.get("input", "")
        expected = test.get("output")
        if not isinstance(test_input, str) or not isinstance(expected, str):
            raise ValueError("Test input and output must be strings")

        result = run(language, code, test_input, time_limit_seconds)
        verdict = result["verdict"]
        if verdict == "Executed":
            verdict = (
                "Accepted"
                if normalize_output(result["stdout"]) == normalize_output(expected)
                else "Wrong Answer"
            )

        item = {"test": index, "verdict": verdict}
        if result.get("time") is not None:
            item["time"] = result["time"]
        if verdict not in ("Accepted", "Wrong Answer"):
            item["stderr"] = result.get("stderr", "")
        results.append(item)
        if verdict != "Accepted":
            break

    verdicts = [item["verdict"] for item in results]
    if len(results) == len(tests) and all(v == "Accepted" for v in verdicts):
        overall_verdict = "Accepted"
    else:
        priority = (
            "Compilation Error",
            "Judge Error",
            "Time Limit Exceeded",
            "Runtime Error",
            "Wrong Answer",
        )
        overall_verdict = next((v for v in priority if v in verdicts), "Judge Error")

    return {
        "verdict": overall_verdict,
        "all_passed": overall_verdict == "Accepted",
        "passed": sum(item["verdict"] == "Accepted" for item in results),
        "total": len(tests),
        "tests": results,
    }
