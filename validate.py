#!/usr/bin/env python3
"""Build README.md from README.src.md, re-checking every cited reference first.

Each reference in evidence.json is a pull request. It is looked up on the GitHub
API, or on the Forgejo instance named by its "forge" key, and classified:

  merged      the claim holds; cited normally
  open        cited as "in review"
  closed      the claim no longer holds; dropped from the prose, flagged
  unreachable the check itself failed; kept, but marked "unverified"

Nothing that fails a check is left looking verified. Standard library only.

    GITHUB_TOKEN=... python validate.py
"""

import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
NUMBERS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
PERSONAL_PLACEHOLDER = "<!-- personal line goes here -->"


def words(n):
    return NUMBERS[n] if n < len(NUMBERS) else str(n)


def fetch_pr(ref, token, forge=None):
    repo, number = ref.split("#")
    headers = {"Accept": "application/json", "User-Agent": "profile-validator"}
    if forge:  # Forgejo returns the same fields; never send it the GitHub token
        api, page = f"{forge}/api/v1/repos/{repo}/pulls/{number}", f"{forge}/{repo}/pulls/{number}"
    else:
        api, page = f"https://api.github.com/repos/{repo}/pulls/{number}", f"https://github.com/{repo}/pull/{number}"
        headers["Accept"] = "application/vnd.github+json"
        if token:
            headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(api, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            pr = json.load(resp)
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        return {"status": "unreachable", "error": str(exc), "url": page}
    if pr.get("merged_at"):
        status = "merged"
    elif pr.get("state") == "open":
        status = "open"
    else:
        status = "closed"
    return {"status": status, "title": pr["title"], "url": pr["html_url"],
            "merged": (pr.get("merged_at") or "")[:10]}


class Renderer:
    def __init__(self, evidence, results):
        self.evidence, self.results = evidence, results
        self.order = []  # footnote order: first citation wins

    def cite(self, key):
        if key not in self.order:
            self.order.append(key)
        return f"[^{self.order.index(key) + 1}]"

    def ref(self, key):
        r = self.results[key]
        if r["status"] == "closed":
            return ""  # the claim no longer holds: don't cite it as if it did
        mark = self.cite(key)
        return mark + (" (unverified)" if r["status"] == "unreachable" else "")

    def upstream(self):
        keys = [k for k, e in self.evidence.items() if e.get("upstream")]
        merged = [k for k in keys if self.results[k]["status"] == "merged"]
        review = [k for k in keys if self.results[k]["status"] == "open"]
        unsure = [k for k in keys if self.results[k]["status"] == "unreachable"]
        if not (merged or review or unsure):
            return ""
        by_project = {}
        for k in sorted(merged, key=lambda k: self.results[k]["merged"]):
            by_project.setdefault(self.evidence[k]["project"], []).append(k)
        parts = [p + "".join(self.cite(k) for k in ks) for p, ks in by_project.items()]
        projects = " and ".join(parts) if len(parts) <= 2 else ", ".join(parts[:-1]) + " and " + parts[-1]
        bits = []
        if merged:
            bits.append(f"{words(len(merged))} merged into {projects}")
        if review:
            bits.append(f"{words(len(review))} in review" + "".join(self.cite(k) for k in review))
        if unsure:
            bits.append(f"{words(len(unsure))} unverified today" + "".join(self.cite(k) for k in unsure))
        out = ", ".join(bits)
        return "So far: " + out + "."

    def footnotes(self):
        lines = []
        for i, key in enumerate(self.order, 1):
            r = self.results[key]
            name = self.evidence[key]["pr"]
            if r["status"] == "unreachable":
                lines.append(f"[^{i}]: [{name}]({r['url']}). Unverified: the check failed on its last run.")
                continue
            state = {"merged": f"Merged {r['merged']}.", "open": "In review."}[r["status"]]
            lines.append(f"[^{i}]: [{name}]({r['url']}): {r['title']}. {state}")
        return "\n".join(lines)


def main():
    token = os.environ.get("GITHUB_TOKEN")
    with open(os.path.join(HERE, "evidence.json")) as fh:
        evidence = {k: v for k, v in json.load(fh).items() if not k.startswith("_")}
    with open(os.path.join(HERE, "README.src.md")) as fh:
        src = fh.read()
    personal_path = os.path.join(HERE, "personal.txt")
    personal = open(personal_path).read().strip() if os.path.exists(personal_path) else PERSONAL_PLACEHOLDER

    results = {k: fetch_pr(e["pr"], token, e.get("forge")) for k, e in evidence.items()}
    r = Renderer(evidence, results)

    def sub(m):
        name, _, arg = m.group(1).partition(":")
        if name == "ref":
            return r.ref(arg)
        if name == "upstream":
            return r.upstream()
        if name == "personal":
            return personal
        if name == "footer":
            return "{{footer}}"  # filled in once every claim has been checked
        raise SystemExit(f"unknown placeholder {{{{{m.group(1)}}}}}")

    body = re.sub(r"\{\{([^}]+)\}\}", sub, src)

    held = sum(v["status"] in ("merged", "open") for v in results.values())
    flagged = len(results) - held
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    footer = (f"References re-checked daily by a GitHub Action. Last run {today}: "
              f"{len(results)} checked, {held} grounded" + (f", {flagged} flagged" if flagged else "")
              + ", 0 silent errors.")
    body = body.replace("{{footer}}", footer)
    body = re.sub(r"\n{3,}", "\n\n", body).rstrip() + "\n\n" + r.footnotes() + "\n"

    with open(os.path.join(HERE, "README.md"), "w") as fh:
        fh.write(body)
    for k, v in results.items():
        print(f"{v['status']:<12} {evidence[k]['pr']}", file=sys.stderr)


if __name__ == "__main__":
    main()
