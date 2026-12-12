# /// script
# requires-python = ">=3.12"
# ///
"""Build and publish the planner image (PUBLISH.md, *Every release*) in one command.

    uv run mes_bridge/publish.py v0.2.1               # checks, tests, build, push, git tag
    uv run mes_bridge/publish.py v0.2.1 --build-only  # checks, tests, build; nothing leaves this machine

Run from anywhere in the repository; Docker Desktop running and `docker login ghcr.io` done (PUBLISH.md, *Once*).
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

IMAGE = "ghcr.io/fidentis-gmbh/mes-planner"
ROOT = Path(__file__).resolve().parents[1]


def run(*cmd: str, cwd: Path = ROOT) -> None:
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def out(*cmd: str) -> str:
    return subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def fail(msg: str) -> None:
    sys.exit(f"publish: {msg}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("version", help="the new version, e.g. v0.2.1 (never reuse one)")
    p.add_argument("--build-only", action="store_true", help="build the image, but do not push or tag")
    p.add_argument("--skip-tests", action="store_true", help="do not run the bridge tests first")
    a = p.parse_args()
    v, tag = a.version, f"{IMAGE}:{a.version}"
    if not re.fullmatch(r"v\d+\.\d+\.\d+", v):
        fail(f"version {v!r} is not of the form v1.2.3")
    # the image is the committed state, not the working copy (untracked files are outside the .dockerignore whitelist)
    if dirty := out("git", "status", "--porcelain", "--untracked-files=no"):
        fail(f"uncommitted changes:\n{dirty}")
    if out("git", "tag", "--list", f"planner-{v}") or out("git", "ls-remote", "--tags", "origin", f"planner-{v}"):
        fail(f"the git tag planner-{v} exists already: that version was published")
    if not a.build_only and subprocess.run(["docker", "manifest", "inspect", tag], capture_output=True).returncode == 0:
        fail(f"{tag} is in the registry already")
    if not a.skip_tests:
        run("uv", "run", "pytest", "-q", cwd=ROOT / "mes_bridge")
    rev = out("git", "rev-parse", "HEAD")
    run(
        "docker",
        "build",
        "-f",
        "mes_bridge/Dockerfile",
        "-t",
        tag,
        "--label",
        f"org.opencontainers.image.revision={rev}",
        ".",
    )
    if a.build_only:
        print(f"built {tag} from {rev[:7]}; not pushed")
        return
    run("docker", "push", tag)
    run("git", "tag", f"planner-{v}", rev)
    run("git", "push", "origin", f"planner-{v}")
    print(f"published {tag} from {rev[:7]}; set PLANNER_TAG={v} in the MES")


if __name__ == "__main__":
    main()
