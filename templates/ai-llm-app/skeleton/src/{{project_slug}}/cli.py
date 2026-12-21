"""CLI entry point: python -m {{project_slug}}.cli "your question" """

import sys

from .llm import LLM
from .service import answer

if __name__ == "__main__":
    print(answer(" ".join(sys.argv[1:]), LLM()).text)
