import os
import sys
import tempfile
import subprocess
import time
import shutil

# Locate executables
PYTHON_EXE = r"C:\Users\LEGION\AppData\Local\Programs\Python\Python312\python.exe"
if not os.path.exists(PYTHON_EXE):
    PYTHON_EXE = sys.executable

NODE_EXE = r"C:\Users\LEGION\AppData\Local\Microsoft\WinGet\Packages\OpenJS.NodeJS.LTS_Microsoft.Winget.Source_8wekyb3d8bbwe\node-v24.20.0-win-x64\node.exe"
GPP_EXE = r"C:\MinGW\bin\g++.exe"

def run_single_case(code: str, language: str, input_data: str, timeout_sec: float = 3.0):
    """
    Executes student code with input_data through stdin and returns:
    (stdout, stderr, exit_code, exec_time_ms, verdict_code)
    """
    temp_dir = tempfile.mkdtemp(prefix="algokav_judge_")
    try:
        lang = language.lower().strip()
        start_time = time.time()
        
        if lang in ["python", "py", "python3"]:
            script_path = os.path.join(temp_dir, "solution.py")
            with open(script_path, "w", encoding="utf-8") as f:
                f.write(code)
            
            try:
                proc = subprocess.run(
                    [PYTHON_EXE, script_path],
                    input=input_data,
                    text=True,
                    capture_output=True,
                    timeout=timeout_sec
                )
                elapsed_ms = int((time.time() - start_time) * 1000)
                if proc.returncode != 0:
                    return proc.stdout, proc.stderr, proc.returncode, elapsed_ms, "Runtime Error"
                return proc.stdout, proc.stderr, 0, elapsed_ms, "OK"
            except subprocess.TimeoutExpired:
                return "", "Execution timed out.", -1, int(timeout_sec * 1000), "Time Limit Exceeded"

        elif lang in ["cpp", "c++", "c"]:
            cpp_path = os.path.join(temp_dir, "solution.cpp")
            exe_path = os.path.join(temp_dir, "solution.exe")
            with open(cpp_path, "w", encoding="utf-8") as f:
                f.write(code)

            # Compile
            compile_start = time.time()
            c_proc = subprocess.run(
                [GPP_EXE if os.path.exists(GPP_EXE) else "g++", "-O2", cpp_path, "-o", exe_path],
                capture_output=True,
                text=True,
                timeout=8.0
            )
            if c_proc.returncode != 0:
                return "", c_proc.stderr, c_proc.returncode, 0, "Compilation Error"

            # Execute
            exec_start = time.time()
            try:
                proc = subprocess.run(
                    [exe_path],
                    input=input_data,
                    text=True,
                    capture_output=True,
                    timeout=timeout_sec
                )
                elapsed_ms = int((time.time() - exec_start) * 1000)
                if proc.returncode != 0:
                    return proc.stdout, proc.stderr, proc.returncode, elapsed_ms, "Runtime Error"
                return proc.stdout, proc.stderr, 0, elapsed_ms, "OK"
            except subprocess.TimeoutExpired:
                return "", "Execution timed out.", -1, int(timeout_sec * 1000), "Time Limit Exceeded"

        elif lang in ["javascript", "js", "node"]:
            js_path = os.path.join(temp_dir, "solution.js")
            with open(js_path, "w", encoding="utf-8") as f:
                f.write(code)

            try:
                node_cmd = NODE_EXE if os.path.exists(NODE_EXE) else "node"
                proc = subprocess.run(
                    [node_cmd, js_path],
                    input=input_data,
                    text=True,
                    capture_output=True,
                    timeout=timeout_sec
                )
                elapsed_ms = int((time.time() - start_time) * 1000)
                if proc.returncode != 0:
                    return proc.stdout, proc.stderr, proc.returncode, elapsed_ms, "Runtime Error"
                return proc.stdout, proc.stderr, 0, elapsed_ms, "OK"
            except subprocess.TimeoutExpired:
                return "", "Execution timed out.", -1, int(timeout_sec * 1000), "Time Limit Exceeded"

        else:
            return "", f"Language '{language}' not directly supported for local sandbox execution.", 1, 0, "Compilation Error"

    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def normalize_output(text: str) -> str:
    """Normalize line breaks and trailing whitespaces for fair judgment."""
    if text is None:
        return ""
    lines = [line.rstrip() for line in text.strip().splitlines()]
    return "\n".join(lines).strip()

def evaluate_submission(code: str, language: str, test_cases: list):
    """
    Evaluates against a list of test cases: [{'input': '...', 'output': '...'}]
    Returns comprehensive evaluation details.
    """
    passed = 0
    total = len(test_cases)
    max_time_ms = 0
    first_failure = None

    for idx, tc in enumerate(test_cases):
        inp = tc.get("input", "")
        expected = normalize_output(tc.get("output", ""))
        
        stdout, stderr, exit_code, time_ms, status = run_single_case(code, language, inp)
        max_time_ms = max(max_time_ms, time_ms)

        if status == "Compilation Error":
            return {
                "verdict": "Compilation Error",
                "passed_cases": 0,
                "total_cases": total,
                "execution_time_ms": 0,
                "error_message": stderr or "Compilation failed. Check syntax and headers."
            }
        
        if status == "Time Limit Exceeded":
            return {
                "verdict": "Time Limit Exceeded",
                "passed_cases": passed,
                "total_cases": total,
                "execution_time_ms": max_time_ms,
                "error_message": f"Time limit exceeded on testcase {idx + 1}"
            }
        
        if status == "Runtime Error":
            return {
                "verdict": "Runtime Error",
                "passed_cases": passed,
                "total_cases": total,
                "execution_time_ms": max_time_ms,
                "error_message": stderr or f"Runtime error on testcase {idx + 1}"
            }

        actual = normalize_output(stdout)
        if actual == expected:
            passed += 1
        else:
            if not first_failure:
                first_failure = {
                    "case_number": idx + 1,
                    "input": inp,
                    "expected": expected,
                    "actual": actual
                }
            break

    if passed == total:
        return {
            "verdict": "Accepted",
            "passed_cases": passed,
            "total_cases": total,
            "execution_time_ms": max_time_ms,
            "error_message": None
        }
    else:
        return {
            "verdict": "Wrong Answer",
            "passed_cases": passed,
            "total_cases": total,
            "execution_time_ms": max_time_ms,
            "failed_case": first_failure,
            "error_message": f"Wrong Answer on testcase {first_failure['case_number'] if first_failure else 1}"
        }
