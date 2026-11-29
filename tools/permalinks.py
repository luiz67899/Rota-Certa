import argparse
import re
import subprocess
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("repository")
    args = parser.parse_args()
    repo = args.repository.rstrip("/").removesuffix(".git")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    for folder in ("docs", "adrs"):
        for path in Path(folder).glob("*.md"):
            content = path.read_text(encoding="utf-8")
            updated = re.sub(
                r"\(\.\./(rotacerta/[^)#]+\.py)(#L\d+-L\d+)\)",
                lambda match: f"({repo}/blob/{commit}/{match[1]}{match[2]})",
                content,
            )
            path.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
