import re
from agent_langchain import make_agent, run_offline_command

_OFFLINE_PATTERNS = re.compile(
    r"\b(" 
    r"find\s+person|find\s+a\s+person|preset\s+\d+|zoom\s+in|zoom\s+out|" 
    r"left|right|up|down|stop|help|\?" 
    r")\b"
)

def _is_offline_command(text: str) -> bool:
    return bool(_OFFLINE_PATTERNS.search(text.lower()))

def main():
    agent = None
    offline = False
    try:
        agent = make_agent()
    except Exception as exc:
        offline = True
        print(f"LLM unavailable, switching to offline mode: {exc}")

    print("PTZ AI Operator. Try: 'find a person', 'preset 1', 'zoom out', 'stop'")
    while True:
        q = input("> ").strip()
        if not q:
            continue
        if q.lower() in {"exit", "quit"}:
            break
        if offline or _is_offline_command(q):
            print(run_offline_command(q))
            continue
        try:
            out = agent.invoke({"input": q})
            print(out["output"])
        except Exception as exc:
            offline = True
            print(f"LLM error, switching to offline mode: {exc}")
            print(run_offline_command(q))

if __name__ == "__main__":
    main()