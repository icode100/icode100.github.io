"""Count unique authored commits reachable from public branches and release tags."""
from collections import Counter
from datetime import datetime, timezone, timedelta
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from urllib.request import urlopen

OWNER = "icode100"
# Match historical Git author emails without listing personal addresses on the site.
AUTHORS = {
    "19a0651044c3e11b2788c037630749743988428447e0582f1fca524dc73e1251",
    "4ec10d16f8a035d4fb847c4e21bf7d5f3544e670b22bf44167a84d3ffb069a07",
    "769b746dba6af412e7e7433e9a21a9dc5caea8e9cb15f20418b37e7da30cbe69",
    "c891885b5116c43e2368ff3ea68a670550b00ba48a97760c56ac26bf45e750ea",
    "5d7d87647a170d369a5ce80c4ca7b99f5e7b5606cb94ec6ae0fd10a6206b6613",
    "f0a0ccdce5f33fab11ae69fe79eb67d1c5527d5b0e10583ce0690553fb5ce80d",
    "873e2136ad9e497aed51c9cd95ffecfdc06a5c72d9b0e07dc6c0602e978984a9",
    "2268adff4f245fd3a0b50df7452c749ddbbc1ce072853db1e3862bbaa54d4b1b",
}


def repositories():
    page = 1
    while True:
        url = f"https://api.github.com/users/{OWNER}/repos?per_page=100&page={page}"
        with urlopen(url, timeout=30) as response:
            batch = json.load(response)
        for repo in batch:
            if not repo["private"]:
                yield repo["name"]
        if len(batch) < 100:
            return
        page += 1


def history(repo):
    with TemporaryDirectory() as temp:
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=temp, timeout=120)

        git("init", "--bare", "-q")
        git("fetch", "-q", "--filter=tree:0", "--no-tags",
            f"https://github.com/{OWNER}/{repo}.git",
            "+refs/heads/*:refs/heads/*", "+refs/tags/*:refs/tags/*")
        return git("log", "--all", "--format=%H %as %ae").splitlines()


def generate(repos, read_history=history):
    commits = {}
    for repo in repos:
        for row in read_history(repo):
            sha, day, email = row.split(b" ", 2)
            if sha256(email.strip().lower()).hexdigest() in AUTHORS:
                commits[sha] = day.decode("ascii")
    if not commits:
        raise ValueError("Refusing to replace the calendar with empty data")
    today = datetime.now(timezone(timedelta(hours=5, minutes=30))).date()
    data = {"asOf": today.isoformat(), "counts": Counter(commits.values())}
    path = Path(__file__).resolve().parents[1] / "data/github_activity.json"
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")
    print(f"{len(commits)} commits across {len(data['counts'])} days")


if __name__ == "__main__":
    generate(repositories())
