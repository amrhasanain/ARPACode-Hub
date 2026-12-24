import os

import httpx

ONLINECOMPILER_URL = "https://api.onlinecompiler.io/api/run-code-sync/"
LANGUAGE_TIME_MULTIPLIERS = {"cpp": 1, "python": 5}
COMPILERS = {"python": "python-3.14", "cpp": "g++-15-cpp23"}


class JudgeError(Exception):
    pass


def service_error_message(error):
    if isinstance(error, httpx.TimeoutException):
        return "Judge service timed out. Please try again later."
    if isinstance(error, httpx.HTTPStatusError):
        status = error.response.status_code
        if status in (401, 403):
            return "OnlineCompiler API key is invalid or not authorized."
        if status == 429:
            return "Judge service rate limit reached. Please try again later."
        if status >= 500:
            return "Judge service is temporarily unavailable. Please try again later."
        return f"Judge service returned HTTP {status}. Please contact the administrator."
    return "Could not connect to the judge service"


def normalize_output(output):
    output = (output or "").replace("\r\n", "\n").replace("\r", "\n")
    return "\n".join(line.rstrip() for line in output.split("\n")).strip()


def run(language, code, stdin="", time_limit_seconds=1.5):
    if language not in COMPILERS:
        raise ValueError("Language must be 'python' or 'cpp'")
    if not isinstance(code, str) or not code.strip():
        raise ValueError("Code cannot be empty")
    if not isinstance(stdin, str):
        raise ValueError("stdin must be a string")
    if not 0.1 <= float(time_limit_seconds) <= 3:
        raise ValueError("Base time limit must be between 0.1 and 3 seconds")
    api_key = os.getenv("ONLINECOMPILER_API_KEY", "").strip()
    if not api_key:
        raise JudgeError("OnlineCompiler API key is not configured.")

    limit = float(time_limit_seconds) * LANGUAGE_TIME_MULTIPLIERS[language]
    response = httpx.post(
        ONLINECOMPILER_URL,
        headers={"Authorization": api_key},
        json={"compiler": COMPILERS[language], "code": code, "input": stdin,
              "time_limit": limit},
        timeout=90,
    )
    response.raise_for_status()
    try:
        data = response.json()
    except ValueError as error:
        raise JudgeError("Invalid response from OnlineCompiler.") from error
    if not isinstance(data, dict) or data.get("status") not in ("success", "error"):
        raise JudgeError("Invalid response from OnlineCompiler.")
    if "exit_code" not in data or data["exit_code"] is None:
        raise JudgeError("OnlineCompiler could not process the submission.")
    exit_code = data["exit_code"]
    stderr = str(data.get("error") or "")
    try:
        elapsed = float(data["time"]) if data.get("time") is not None else None
    except (ValueError, TypeError):
        elapsed = None
    if exit_code == 124:
        verdict = "Time Limit Exceeded"
    elif exit_code != 0 or data["status"] == "error":
        compile_markers = ("compilation error", "compilation failed", "compile error")
        if language == "cpp" and (any(m in stderr.lower() for m in compile_markers)
                                  or "error:" in stderr.lower() and "main.cpp" in stderr):
            verdict = "Compilation Error"
        else:
            verdict = "Runtime Error"
    else:
        verdict = "Executed"
    return {"verdict": verdict, "stdout": data.get("output") or "", "stderr": stderr,
            "time": elapsed, "memory": data.get("memory")}


def judge(language, code, tests, time_limit_seconds=1.5):
    if language not in LANGUAGE_TIME_MULTIPLIERS:
        raise ValueError("Language must be 'python' or 'cpp'")
    if not isinstance(tests, list) or not tests:
        raise ValueError("Provide at least one test")
    results = []
    for index, test in enumerate(tests, start=1):
        if not isinstance(test, dict):
            raise ValueError("Each test must be a dictionary")
        test_input, expected = test.get("input", ""), test.get("output")
        if not isinstance(test_input, str) or not isinstance(expected, str):
            raise ValueError("Test input and output must be strings")
        result = run(language, code, test_input, time_limit_seconds)
        verdict = result["verdict"]
        if verdict == "Executed":
            verdict = "Accepted" if normalize_output(result["stdout"]) == normalize_output(expected) else "Wrong Answer"
        item = {"test": index, "verdict": verdict}
        if result.get("time") is not None:
            item["time"] = result["time"]
        if verdict not in ("Accepted", "Wrong Answer"):
            item["stderr"] = result.get("stderr", "")
        results.append(item)
        if verdict != "Accepted":
            break
    overall = results[-1]["verdict"]
    return {"verdict": overall, "all_passed": overall == "Accepted" and len(results) == len(tests),
            "passed": sum(item["verdict"] == "Accepted" for item in results),
            "total": len(tests), "tests": results}
