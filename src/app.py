import subprocess


def lookup(user_input: str):
    subprocess.run(user_input, shell=True)
    return eval(user_input)
