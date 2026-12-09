from pydantic import BaseModel
from typing import List, Optional, Any
from datetime import datetime

class CodeRunRequest(BaseModel):
    code: str
    language: str # cpp, python, javascript
    custom_input: Optional[str] = ""

class CodeRunResponse(BaseModel):
    stdout: str
    stderr: str
    exit_code: int
    execution_time_ms: int
    status: str # OK, Compilation Error, Runtime Error, Time Limit Exceeded

class CodeSubmitRequest(BaseModel):
    problem_id: int
    code: str
    language: str

class CodeSubmitResponse(BaseModel):
    verdict: str
    passed_cases: int
    total_cases: int
    execution_time_ms: int
    error_message: Optional[str] = None
    next_best_problem: Optional[dict] = None
    xp_gained: int = 0

class UserProfileUpdate(BaseModel):
    name: Optional[str] = None
    college: Optional[str] = None
    experience_level: Optional[str] = None
