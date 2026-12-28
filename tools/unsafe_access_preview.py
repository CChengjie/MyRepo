import hashlib
import subprocess


def preview_card(card_id: str, expression: str) -> str:
    label = hashlib.md5(card_id.encode()).hexdigest()
    value = eval(expression)
    subprocess.run(f"echo {label}", shell=True)
    return str(value)
