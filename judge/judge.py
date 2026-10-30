import httpx
from functools import lru_cache

WANDBOX_URL = "https://wandbox.org/api"
HTTP_TIMEOUT = 90

client = httpx.Client(timeout=HTTP_TIMEOUT)


class JudgeError(Exception):
    pass


@lru_cache(maxsize=1)
def get_compilers():
    response = client.get(f"{WANDBOX_URL}/list.json")
    response.raise_for_status()
    return response.json()


def get_compiler(language):
    compilers = get_compilers()

    if language == "python":
        candidates = [
            compiler
            for compiler in compilers
            if compiler.get("language", "").lower() == "python"
            and "cpython-" in compiler.get("name", "").lower()
            and "head" not in compiler.get("name", "").lower()
        ]

    elif language == "cpp":
        candidates = [
            compiler
            for compiler in compilers
            if compiler.get("language", "").lower() in ("c++", "cpp")
            and compiler.get("name", "").lower().startswith(("gcc", "g++"))
            and "head" not in compiler.get("name", "").lower()
        ]

    else:
        raise ValueError("Language must be 'python' or 'cpp'")

    if not candidates:
        raise JudgeError(f"No stable compiler found for {language}")

    return candidates[0]["name"]


def normalize_output(output):
    output = output.replace("\r\n", "\n").replace("\r", "\n")
    return "\n".join(line.rstrip() for line in output.split("\n")).strip()


def run(language, code, stdin=""):
    if language not in ("python", "cpp"):
        raise ValueError("Language must be 'python' or 'cpp'")

    if not isinstance(code, str) or not code.strip():
        raise ValueError("Code cannot be empty")

    if not isinstance(stdin, str):
        raise ValueError("stdin must be a string")

    compiler = get_compiler(language)

    response = client.post(
        f"{WANDBOX_URL}/compile.json",
        json={
            "compiler": compiler,
            "code": code,
            "stdin": stdin,
            "save": False,
        },
    )
    response.raise_for_status()
    data = response.json()

    compiler_error = data.get("compiler_error") or ""
    compiler_message = data.get("compiler_message") or ""
    compiler_output = data.get("compiler_output") or ""

    stdout = data.get("program_output") or ""
    stderr = data.get("program_error") or ""
    exit_code = data.get("exitCode")
    signal = data.get("signal")

    if compiler_error or compiler_message:
        return {
            "verdict": "Compilation Error",
            "stdout": "",
            "stderr": compiler_error or compiler_message,
            "compiler": compiler,
        }

    if exit_code not in (None, 0, "0") or signal:
        return {
            "verdict": "Runtime Error",
            "stdout": stdout,
            "stderr": stderr or compiler_output,
            "compiler": compiler,
        }

    if exit_code is None and stderr:
        return {
            "verdict": "Runtime Error",
            "stdout": stdout,
            "stderr": stderr,
            "compiler": compiler,
        }

    return {
        "verdict": "Executed",
        "stdout": stdout,
        "stderr": stderr,
        "exit_code": exit_code,
        "compiler": compiler,
    }


def judge(language, code, tests):
    if not isinstance(tests, list) or not tests:
        raise ValueError("Provide at least one test")

    results = []

    for index, test in enumerate(tests, start=1):
        if not isinstance(test, dict):
            raise ValueError("Each test must be a dictionary")

        test_input = test.get("input", "")
        expected = test.get("output")

        if not isinstance(test_input, str):
            raise ValueError("Test input must be a string")

        if not isinstance(expected, str):
            raise ValueError("Test output must be a string")

        result = run(language, code, test_input)
        verdict = result["verdict"]

        item = {
            "test": index,
            "verdict": verdict,
        }

        if verdict == "Executed":
            actual_output = normalize_output(result["stdout"])
            expected_output = normalize_output(expected)

            item["verdict"] = (
                "Accepted"
                if actual_output == expected_output
                else "Wrong Answer"
            )
        else:
            item["stderr"] = result.get("stderr", "")

        results.append(item)

        if verdict in ("Compilation Error", "Judge Error"):
            break

    verdicts = [item["verdict"] for item in results]
    all_passed = (
        len(results) == len(tests)
        and all(verdict == "Accepted" for verdict in verdicts)
    )

    if all_passed:
        overall_verdict = "Accepted"
    elif "Compilation Error" in verdicts:
        overall_verdict = "Compilation Error"
    elif "Judge Error" in verdicts:
        overall_verdict = "Judge Error"
    elif "Runtime Error" in verdicts:
        overall_verdict = "Runtime Error"
    elif "Wrong Answer" in verdicts:
        overall_verdict = "Wrong Answer"
    else:
        overall_verdict = "Judge Error"

    return {
        "verdict": overall_verdict,
        "all_passed": all_passed,
        "passed": sum(
            item["verdict"] == "Accepted"
            for item in results
        ),
        "total": len(tests),
        "tests": results,
    }
