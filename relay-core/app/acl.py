ACL = {
    ("front", "local"): {"wake", "status"},
    ("front", "pc"): {"sleep", "shutdown", "reboot", "beep_test", "status"},
}

def is_allowed(origin_role: str, target_role: str, action: str) -> bool:
    return action in ACL.get((origin_role, target_role), set())
