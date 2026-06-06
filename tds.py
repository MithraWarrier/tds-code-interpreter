from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sys
from io import StringIO
import traceback
import re

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class CodeRequest(BaseModel):
    code: str


def execute_python_code(code: str) -> dict:
    old_stdout = sys.stdout
    sys.stdout = StringIO()

    try:
        exec(code)
        output = sys.stdout.getvalue()

        return {
            "success": True,
            "output": output
        }

    except Exception:
        output = traceback.format_exc()

        return {
            "success": False,
            "output": output
        }

    finally:
        sys.stdout = old_stdout


def analyze_error(code: str, tb: str):
    """
    Simple line extractor from traceback.
    If you later want AI, replace this function.
    """
    matches = re.findall(r'line (\d+)', tb)

    if matches:
        return [int(matches[-1])]

    return []


@app.get("/")
def home():
    return {"message": "working"}


@app.post("/code-interpreter")
def code_interpreter(request: CodeRequest):

    result = execute_python_code(request.code)

    # Successful execution
    if result["success"]:
        return {
            "error": [],
            "result": result["output"]
        }

    # Error execution
    error_lines = analyze_error(
        request.code,
        result["output"]
    )

    return {
        "error": error_lines,
        "result": result["output"]
    }