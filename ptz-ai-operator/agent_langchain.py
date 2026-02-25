from __future__ import annotations
import re
from typing import Any
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage
from auto_center import auto_center_person
from ptzoptics import preset_call, ptz_stop, zoom, zoom_stop, pulse_move

def _find_person_and_center() -> dict:
    return auto_center_person()

@tool
def find_person_and_center() -> dict:
    "Search for a person and center them in frame."
    return _find_person_and_center()

def _go_preset(n: int) -> str:
    preset_call(n)
    return f"Moved to preset {n}"

@tool
def go_preset(n: int) -> str:
    "Go to a PTZ preset position number."
    return _go_preset(n)

def _stop_camera() -> str:
    ptz_stop()
    zoom_stop()
    return "Stopped."

@tool
def stop_camera() -> str:
    "Stop pan/tilt/zoom motion."
    return _stop_camera()

def _nudge(direction: str, ms: int = 200) -> str:
    direction = direction.lower()
    if direction not in {"left", "right", "up", "down"}:
        return "Invalid direction."
    pulse_move(direction, ms=ms, pan_speed=10, tilt_speed=10)
    return f"Nudged {direction} for {ms}ms."

@tool
def nudge(direction: str, ms: int = 200) -> str:
    "Small nudge move: direction in {LEFT,RIGHT,UP,DOWN}."
    return _nudge(direction, ms=ms)

def _zoom_step(direction: str, ms: int = 250) -> str:
    direction = direction.lower()
    if direction == "in":
        zoom("zoomin", speed=3)
    elif direction == "out":
        zoom("zoomout", speed=3)
    else:
        return "Invalid zoom direction."
    import time
    time.sleep(ms / 1000)
    zoom_stop()
    return f"Zoomed {direction} for {ms}ms."

@tool
def zoom_step(direction: str, ms: int = 250) -> str:
    "Zoom briefly: direction in {IN,OUT}."
    return _zoom_step(direction, ms=ms)

def run_offline_command(text: str) -> str:
    t = text.strip().lower()
    if not t:
        return "No command."

    if t in {"help", "?"}:
        return (
            "Offline mode commands: 'find a person', 'preset 1', 'zoom in', "
            "'zoom out', 'left/right/up/down', 'stop'."
        )

    if "find a person" in t or "find person" in t:
        result = _find_person_and_center()
        return f"Auto-center result: {result}"

    preset_match = re.search(r"preset\s+(\d+)", t)
    if preset_match:
        return _go_preset(int(preset_match.group(1)))

    if "stop" in t:
        return _stop_camera()

    if "zoom out" in t or "zoomout" in t:
        return _zoom_step("out")
    if "zoom in" in t or "zoomin" in t:
        return _zoom_step("in")

    ms_match = re.search(r"(\d+)\s*ms", t)
    ms = int(ms_match.group(1)) if ms_match else 200

    if "left" in t:
        return _nudge("left", ms=ms)
    if "right" in t:
        return _nudge("right", ms=ms)
    if "up" in t:
        return _nudge("up", ms=ms)
    if "down" in t:
        return _nudge("down", ms=ms)

    return (
        "Offline mode: unrecognized command. Try: 'find a person', "
        "'preset 1', 'zoom in/out', 'left/right/up/down', 'stop'."
    )

def make_agent():
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    tools = [find_person_and_center, go_preset, stop_camera, nudge, zoom_step]

    system = SystemMessage(content=
        "You control a PTZ camera using tools. "
        "Be safe: prefer small nudges, stop after motion, and don't loop forever. "
        "If user says 'find a person', call find_person_and_center. "
        "If user says 'preset X', call go_preset(X). "
        "If user says 'stop', call stop_camera."
    )

    from langchain.agents import create_tool_calling_agent, AgentExecutor
    from langchain_core.prompts import ChatPromptTemplate

    prompt = ChatPromptTemplate.from_messages([
        system,
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}")
    ])
    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True)