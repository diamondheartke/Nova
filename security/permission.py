"""Approval policy for privileged Nova tool calls."""

import json


class PermissionManager:
    def __init__(self, approval_handler=None):
        self.approval_handler = approval_handler

    def check(self, definition, arguments):
        if definition.permission != "user_approval":
            return "allowed"

        # Non-interactive interfaces must not execute privileged operations.
        if not callable(self.approval_handler):
            return "approval_required"

        return "allowed" if self.approval_handler(definition, arguments) else "denied"


def console_approval(definition, arguments):
    print("\n[NOVA PERMISSION REQUEST]")
    print("Tool: {}".format(definition.name))
    print("Risk: {}".format(definition.risk))
    print("Arguments:")
    print(json.dumps(arguments, indent=2, ensure_ascii=False))
    answer = input("Approve this exact operation? [y/N]: ").strip().lower()
    return answer in ("y", "yes")


# Compatibility helper for older imports. It only asks for approval;
# it never executes the requested function itself.
def ask_permission(tool, arguments, reason=""):
    print("\nNova requests permission to use: {}".format(tool))
    if reason:
        print("Reason: {}".format(reason))
    print(json.dumps(arguments, indent=2, ensure_ascii=False))
    answer = input("Approve this exact operation? [y/N]: ").strip().lower()
    return answer in ("y", "yes")
