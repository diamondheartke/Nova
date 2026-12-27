from functools import wraps

def ask_permission(tool):
    def wraps(*args, **kwargs):
        result = tool(*args, **kwargs)
        permit = input(f"Nova is trying to use {tool}. Purpose: {reason}. Do you wish to allow(Y|N): ").lower().strip()
        if permit == "y":
            return result
        else:
            reason = input("Give a reason for denail of request: ")
            return f"[ERROR] User rejected your request!, reason: {reason}"
        
    return wraps