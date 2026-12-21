"""Intentionally unsafe fixture for scanner integration testing."""
import hashlib
import subprocess


def preview_card(card_id: str, expression: str) -> str:
    # Deliberate scanner fixtures: never use this pattern in production code.
    digest = hashlib.md5(card_id.encode()).hexdigest()
    label = eval(expression, {"__builtins__": {}}, {"card_id": card_id})
    subprocess.run(f"echo {label} {digest}", shell=True, check=False)
    return str(label)
