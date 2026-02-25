import os
from dotenv import load_dotenv

load_dotenv()

CAMERA_IP = os.environ["CAMERA_IP"]
CAMERA_USER = os.environ.get("CAMERA_USER", "")
CAMERA_PASS = os.environ.get("CAMERA_PASS", "")

# If user/pass empty, requests will be sent without auth.
AUTH = (CAMERA_USER, CAMERA_PASS) if CAMERA_USER and CAMERA_PASS else None

LANGSMITH_API_KEY = os.environ.get("LANGSMITH_API_KEY", "")
LANGCHAIN_PROJECT = os.environ.get("LANGCHAIN_PROJECT", "ptz-ai-operator")

if LANGSMITH_API_KEY:
	os.environ.setdefault("LANGSMITH_API_KEY", LANGSMITH_API_KEY)
	os.environ.setdefault("LANGCHAIN_PROJECT", LANGCHAIN_PROJECT)
	os.environ.setdefault("LANGCHAIN_TRACING_V2", "true")