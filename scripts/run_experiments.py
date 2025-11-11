
#!/usr/bin/env python
"""
Compare different memory / prompt strategies for token savings.
"""
from dotenv import load_dotenv
load_dotenv()
import os,sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import json
from agentsociety.experiments import run_all_strategies


def main():
    results = run_all_strategies()
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
