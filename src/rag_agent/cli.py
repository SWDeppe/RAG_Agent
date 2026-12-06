import fire
from dotenv import load_dotenv

from .CLI import CLI


def main() -> None:
    load_dotenv()
    fire.Fire(CLI)
