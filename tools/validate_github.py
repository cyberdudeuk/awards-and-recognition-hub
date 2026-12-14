"""Validate .github: every YAML file parses, every workflow pins third-party actions to a full commit SHA,
every issue form named by the page exists, and the CodeQL steps share one version and one Dependabot group
(Dependabot raised init and analyze as separate pull requests, #33 and #35, and each failed, 14 Dec 2026)."""
import glob, os, re, sys
import yaml  # PyYAML
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def codeql_problems(workflows, dependabot):
    """workflows: {name: text}; dependabot: text. CodeQL steps must share one commit and move as one Dependabot group."""
    out = []
    for name, text in workflows.items():
        if len(set(re.findall(r"github/codeql-action/[\w-]+@([0-9a-f]{40})", text))) > 1:
            out.append("%s: CodeQL steps use different versions" % name)
    if any("github/codeql-action" in t for t in workflows.values()) and "github/codeql-action*" not in dependabot:
        out.append(".github/dependabot.yml: no group moves the CodeQL steps together")
    return out


def main():
    bad = []
    for f in glob.glob(os.path.join(ROOT, ".github/**/*.yml"), recursive=True):
        rel = os.path.relpath(f, ROOT)
        try: yaml.safe_load(open(f, encoding="utf8"))
        except yaml.YAMLError as e: bad.append("%s: invalid YAML (%s)" % (rel, str(e).splitlines()[0]))
        for u in re.findall(r"uses:\s*([^\s#]+)", open(f, encoding="utf8").read()):
            if u.startswith("./"): continue
            if not re.search(r"@[0-9a-f]{40}$", u): bad.append("%s: action not pinned to a commit SHA: %s" % (rel, u))
    app = "".join(open(f, encoding="utf8").read() for f in glob.glob(os.path.join(ROOT, "src/app/*.js")))
    for t in sorted(set(re.findall(r'"([a-z_]+\.yml)"', app))):
        if not (os.path.exists(os.path.join(ROOT, ".github/ISSUE_TEMPLATE", t)) or os.path.exists(os.path.join(ROOT, ".github/workflows", t)) or os.path.exists(os.path.join(ROOT, ".github", t))):
            bad.append("page names %s but the repository has no such file" % t)
    wfs = {os.path.relpath(f, ROOT): open(f, encoding="utf8").read() for f in glob.glob(os.path.join(ROOT, ".github/workflows/*.yml"))}
    dep = os.path.join(ROOT, ".github/dependabot.yml")
    bad += codeql_problems(wfs, open(dep, encoding="utf8").read() if os.path.exists(dep) else "")
    print("github config: %d problem(s)" % len(bad))
    for b in bad: print("  -", b)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
