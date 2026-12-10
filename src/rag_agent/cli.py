import fire
from dotenv import load_dotenv
import sys

from .CLI import CLI


def main() -> None:
    load_dotenv()
    try:
        fire.Fire(CLI)
    except Exception as e:
        print(f"Error programme stoped cause {e}", file=sys.stderr)
        exit(1)
