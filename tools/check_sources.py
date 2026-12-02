"""Weekly: is every organiser page in the source registry still reachable? Writes a Markdown report.

Three outcomes per page (D56):
  ok       the page answered 200
  blocked  the site refused an automated request (401, 403, 429): the page is probably fine, but a
           person must read it in a browser; reported, never counted as broken
  broken   anything else (404, 410, 5xx, DNS or connection failure): the link needs fixing

Exits 1 only when a page is broken, so the workflow opens an issue for real breakage, not for bot checks.
Reading the page is still a person's job."""
import json, os, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCKED = {401, 403, 429}


def classify(status):
    if status == 200:
        return "ok"
    if status in BLOCKED:
        return "blocked"
    return "broken"


def fetch(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "awards-and-recognition-hub source check"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status
    except Exception as e:  # noqa: BLE001 - every failure is reported
        return getattr(e, "code", None) or type(e).__name__


def report(results):
    label = {"ok": "ok", "blocked": "blocked by the site (read it in a browser)", "broken": "**broken**"}
    rows = ["| %s | %s | %s (%s) |" % (c, u, label[k], s) if k != "ok" else "| %s | %s | ok |" % (c, u) for c, u, s, k in results]
    broken = [r for r in results if r[3] == "broken"]
    blocked = [r for r in results if r[3] == "blocked"]
    head = "## Source reachability\n\n%d ok, %d blocked by the site, %d broken.\n\n" % (
        len(results) - len(broken) - len(blocked), len(blocked), len(broken))
    return head + "| Route | Page | Result |\n|---|---|---|\n" + "\n".join(rows) + "\n", len(broken)


def main():
    d = json.load(open(os.path.join(ROOT, "data/portal-data.json"), encoding="utf8"))
    results = []
    for r in d["registry"]:
        st = fetch(r[2])
        results.append((r[0], r[2], st, classify(st)))
    out, nbroken = report(results)
    open(os.environ.get("REPORT", "source-report.md"), "w").write(out)
    print(out)
    sys.exit(1 if nbroken else 0)


if __name__ == "__main__":
    main()
