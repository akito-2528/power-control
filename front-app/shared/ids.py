from uuid import uuid4

def request_id() -> str:
    return f"req_{uuid4().hex}"

def session_id() -> str:
    return f"sess_{uuid4().hex}"
