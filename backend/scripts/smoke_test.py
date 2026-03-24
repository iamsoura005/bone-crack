"""
Quick smoke test that uploads a demo file to the running backend.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import requests


def run(api_base: str, file_path: Path) -> None:
    url = f"{api_base.rstrip('/')}/api/analyze"
    with file_path.open("rb") as handle:
        response = requests.post(url, files={"file": (file_path.name, handle)})
    response.raise_for_status()
    payload = response.json()
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="RadiAI backend smoke test")
    parser.add_argument("--api-base", default="http://localhost:8000")
    parser.add_argument(
        "--file",
        default=str(Path("artifacts/demo/sample_brain.png")),
        help="Path to sample file to analyze.",
    )
    args = parser.parse_args()
    run(args.api_base, Path(args.file))
