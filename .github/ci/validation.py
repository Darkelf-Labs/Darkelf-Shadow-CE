"""Bounded, fail-closed CI evidence lookup and release recovery validation."""

import http.client
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse

WHEEL_PLATFORMS = ("macos-arm64", "windows-x64", "linux-x64", "linux-arm64")
WHEEL_JOBS = {f"Native Rust wheel tests ({platform})" for platform in WHEEL_PLATFORMS}
WHEEL_ARTIFACTS = {f"darkelf-native-{platform}-cp314" for platform in WHEEL_PLATFORMS}
RECOVERY_JOB = "Confirm recovery wheels built (no publication)"
WORKFLOW = ".github/workflows/python-app.yml"


def numeric_id(value):
    return re.fullmatch(r"[0-9]+", str(value)) is not None


def successful_jobs(jobs):
    return {
        job["name"] for job in jobs
        if job["status"] == "completed" and job["conclusion"] == "success"
    }


def successful_run(run, repo, workflow):
    return (
        run["status"] == "completed"
        and run["conclusion"] == "success"
        and (run.get("head_repository") or {}).get("full_name") == repo
        and (run.get("repository") or {}).get("full_name") == repo
        and run["path"].split("@", 1)[0] == workflow
    )


def find_reuse(api, *, repo, workflow, prefix, expected, tree, current_run, event):
    if event not in {"push", "pull_request"}:
        return ""
    opposite = "pull_request" if event == "push" else "push"
    artifact_name = f"{prefix}-{tree}"
    query = urllib.parse.urlencode({"name": artifact_name, "per_page": 100})
    seen = set()
    for artifact in api(f"actions/artifacts?{query}")["artifacts"]:
        if artifact["name"] != artifact_name or artifact["expired"]:
            continue
        run_id = str((artifact.get("workflow_run") or {}).get("id", ""))
        if not numeric_id(run_id) or run_id == current_run or run_id in seen:
            continue
        seen.add(run_id)
        run = api(f"actions/runs/{run_id}")
        if (
            not successful_run(run, repo, workflow)
            or run["event"] != opposite
            or (run.get("head_commit") or {}).get("tree_id") != tree
            or (opposite == "push" and run["head_branch"] != "main")
        ):
            continue
        jobs = api(f"actions/runs/{run_id}/jobs?filter=latest&per_page=100")["jobs"]
        if expected <= successful_jobs(jobs):
            return run_id
    return ""


def validate_recovery(api, *, repo, sha, run_id):
    if not numeric_id(run_id):
        raise ValueError("Recovery run must be a numeric ID")
    run = api(f"actions/runs/{run_id}")
    if (
        not successful_run(run, repo, WORKFLOW)
        or run["head_sha"] != sha
        or run["head_branch"] != "main"
        or run["event"] not in {"push", "workflow_dispatch"}
    ):
        raise ValueError("Recovery run is not successful validation of this exact main SHA")
    jobs = successful_jobs(api(f"actions/runs/{run_id}/jobs?filter=latest&per_page=100")["jobs"])
    required = WHEEL_JOBS | {"lint-build"}
    if run["event"] == "workflow_dispatch":
        required.add(RECOVERY_JOB)
    if not required <= jobs:
        raise ValueError("Recovery run did not build and validate all four native wheels")
    artifacts = api(f"actions/runs/{run_id}/artifacts?per_page=100")["artifacts"]
    names = [artifact["name"] for artifact in artifacts if not artifact["expired"]]
    if any(names.count(name) != 1 for name in WHEEL_ARTIFACTS):
        raise ValueError("Recovery wheels missing, duplicated or expired; start a build-only run")


def make_api(repo):
    # Each request shares the same deadline. The workflow also enforces a
    # hard process timeout, including DNS and slow streaming responses.
    deadline = time.monotonic() + 40

    def api(path):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("CI evidence lookup exceeded its budget")
        # Only the GitHub.com API may receive the CI token. Never follow redirects.
        if os.environ["GITHUB_API_URL"].rstrip("/") != "https://api.github.com":
            raise ValueError("Unexpected GitHub API origin")
        connection = http.client.HTTPSConnection("api.github.com", timeout=min(10, remaining))
        try:
            connection.request(
                "GET",
                f"/repos/{repo}/{path}",
                headers={
                    "Authorization": "Bearer " + os.environ["GH_TOKEN"],
                    "Accept": "application/vnd.github+json",
                    "X-GitHub-Api-Version": "2022-11-28",
                },
            )
            with connection.getresponse() as response:
                if response.status != 200:
                    raise ValueError(f"GitHub API returned HTTP {response.status}")
                result = json.load(response)
        finally:
            connection.close()
        if time.monotonic() >= deadline:
            raise TimeoutError("CI evidence lookup exceeded its budget")
        return result

    return api


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    api = make_api(repo)
    if sys.argv[1:] == ["recovery"]:
        validate_recovery(api, repo=repo, sha=os.environ["GITHUB_SHA"], run_id=os.environ["RUN_ID"])
        print("Verified exact-main recovery run and four unexpired wheel artifacts")
        return
    tree = subprocess.check_output(["git", "rev-parse", "HEAD^{tree}"], text=True).strip()
    try:
        reuse_run = find_reuse(
            api,
            repo=repo,
            workflow=os.environ["WORKFLOW_PATH"],
            prefix=os.environ["PROOF_PREFIX"],
            expected=set(json.loads(os.environ["EXPECTED_JOBS"])),
            tree=tree,
            current_run=os.environ["GITHUB_RUN_ID"],
            event=os.environ["GITHUB_EVENT_NAME"],
        )
    except Exception:
        print("Validation lookup unavailable; running full tests.")
        reuse_run = ""
    with open(os.environ["GITHUB_OUTPUT"], "a") as output:
        print(f"tree={tree}", file=output)
        print(f"reuse_run={reuse_run}", file=output)
    if reuse_run:
        print(f"Reusing successful validation from run {reuse_run}")
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
            print(
                f"Identical Git tree `{tree}` validated by "
                f"[run {reuse_run}]({os.environ['GITHUB_SERVER_URL']}/{repo}/actions/runs/{reuse_run}).",
                file=summary,
            )
    else:
        print("No matching completed full validation; running native tests.")


if __name__ == "__main__":
    main()
