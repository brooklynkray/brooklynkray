"""Fills in the "Latest updates" list in README.md with the newest release of each project. Standard library only."""
import json
import os
import re
import urllib.request
from datetime import datetime

REPOS = {"the-six-heroes": "The Six Heroes", "gunners-gambit": "Gunners' Gambit", "talay": "Talay", "low-tide": "Low Tide", "in-the-dark": "In the Dark", "big-buddha-downhill": "Big Buddha Downhill", "grit": "Grit"}


def releases(repo):
    req = urllib.request.Request(f"https://api.github.com/repos/brooklynkray/{repo}/releases?per_page=3")
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return [x for x in json.load(r) if not x["draft"]]


found = []
for repo, name in REPOS.items():
    for x in releases(repo)[:1]:
        found.append((x["published_at"], name, x["name"] or x["tag_name"], x["html_url"]))
found.sort(reverse=True)

lines = []
for when, name, title, url in found[:5]:
    day = datetime.fromisoformat(when.replace("Z", "+00:00"))
    title = re.sub(r"[\[\]|<>`]", "", title)
    lines.append(f"- **{name}** [{title}]({url}) <sub>{day.day} {day:%b %Y}</sub>")

text = open("README.md", encoding="utf-8").read()
new = re.sub(r"(<!-- latest -->\n).*?(<!-- /latest -->)", lambda m: m[1] + "\n".join(lines) + "\n" + m[2], text, flags=re.S)
if new != text:
    open("README.md", "w", encoding="utf-8").write(new)
