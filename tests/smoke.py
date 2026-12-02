"""Every page renders with no console error, no horizontal overflow and no failing self-check.
Also runs the in-page negatives: every self-check must catch its deliberate break."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from playwright.sync_api import sync_playwright
from _harness import serve, go, routes, settle

ALLOW = {"K20"} if os.environ.get("ALLOW_UNSCANNED") == "1" else set()


def main(width=1280, scheme="light"):
    bad = []
    with serve() as url, sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": width, "height": 900}, color_scheme=scheme)
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_function("window.__ROP"); settle(pg)
        # D54: never test a build that does not match the data (a failed build leaves the old _site behind)
        import json as _j
        want = _j.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data/portal-data.json"), encoding="utf8"))["meta"]["version"]
        got = pg.evaluate("window.__ROP.D.meta.version")
        if got != want:
            print("smoke: _site is %s but data/portal-data.json is %s; rebuild first" % (got, want)); b.close(); return False
        pg.evaluate("()=>{const d=document.querySelector('#splash'); if(d&&d.close) try{d.close()}catch(e){}}")
        # D60: every self-check id names exactly one check
        ids = [c["id"] for c in pg.evaluate("window.__ROP.CHECKS()")]
        names = {}
        for c in pg.evaluate("window.__ROP.CHECKS()"):
            names.setdefault(c["id"], set()).add(c["name"] if "name" in c else c.get("title", ""))
        dup = sorted(k for k, v in names.items() if len(v) > 1)
        if dup: bad.append("self-check ids used by more than one check: %s" % dup)
        neg = pg.evaluate("window.__ROP.runNegatives()")
        missed = [n["id"] for n in neg if not n["caught"]]
        if missed: bad.append("negatives not caught: %s" % missed)
        # D47: buttons placed on gradients must carry their own solid background with AA contrast
        go(pg, url, "#overview-front")
        low = pg.evaluate("""() => { const L = c => { const m = c.match(/[\\d.]+/g).map(Number); const a = m[3] === undefined ? 1 : m[3];
              const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
              return [0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]), a]; };
            return [...document.querySelectorAll('.fhero .btn')].map(b => { const cs = getComputedStyle(b); const [fg] = L(cs.color), [bg, alpha] = L(cs.backgroundColor);
              const r = (Math.max(fg, bg) + 0.05) / (Math.min(fg, bg) + 0.05); return alpha < 1 || r < 4.5 ? b.textContent.trim() + ' ' + r.toFixed(2) + (alpha < 1 ? ' (see-through background)' : '') : null; }).filter(Boolean); }""")
        if low: bad.append("hero buttons below AA on a gradient: %s" % low)
        # D55: every "CR-" in a calendar status names a change record that covers that event
        go(pg, url, "#calendar-agenda")
        badcr = pg.evaluate("""() => { const D = window.__ROP.D, out = [];
            document.querySelectorAll('#panel tbody tr').forEach(tr => { const t = tr.innerText; const m = t.match(/Organiser date \\((?:added|corrected), (CR-\\d+)\\)/);
              if (!m) return; const e = D.events.find(ev => t.includes(ev.uid.split('@')[0])); const c = D.changes.find(x => x.id === m[1]);
              if (!e || !c || !(c.uid === e.uid || (c.uids || []).includes(e.uid))) out.push(m[1] + ' on ' + (e ? e.uid : t.slice(0, 40))); });
            return out; }""")
        if badcr: bad.append("calendar status names the wrong change record: %s" % badcr[:5])
        # D62: the workflow gate note keeps its text out of the icon column
        go(pg, url, "#workflows-nominate")
        if pg.locator("#wfNew").count():
            pg.click("#wfNew"); settle(pg)
            pg.evaluate("() => { const b = document.querySelector('#wfNext'); if (b) b.click(); }"); settle(pg)  # aria-disabled: a person can still press it and is told what is missing
            for _ in range(2):  # the fault appeared only when the note was rewritten after its icon was added
                pg.evaluate("() => { const f = document.querySelector('#wfForm [data-k]:not([type=checkbox]):not(select)'); if (f) f.dispatchEvent(new Event('input', {bubbles: true})); }"); settle(pg)
            narrow = pg.evaluate("""() => { const n = document.querySelector('#wfUnmet'); if (!n) return 'no gate note'; const body = [...n.childNodes].filter(c => (c.nodeType === 3 && c.textContent.trim()));
                const b = n.querySelector('.notebody'); if (n.classList.contains('hasico') && !n.querySelector('.noteico')) return 'icon column with no icon'; return body.length ? 'bare text in the note' : (b && b.getBoundingClientRect().width < 100 ? 'text squeezed to ' + Math.round(b.getBoundingClientRect().width) + 'px' : ''); }""")
            if narrow: bad.append("workflow gate note: %s (D62)" % narrow)
            pg.evaluate("() => { try { Object.keys(localStorage).filter(k => k.startsWith('rop:wf')).forEach(k => localStorage.removeItem(k)); } catch (e) {} }")
        rs = routes(pg)
        for s, t in rs:
            go(pg, url, "#%s-%s" % (s, t))
            info = pg.evaluate("""() => ({ov: document.documentElement.scrollWidth - document.documentElement.clientWidth,
                fails: window.__ROP.CHECKS().filter(c => !c.ok && c.sev==='fail').map(c => c.id + ': ' + c.detail.slice(0,120))})""")
            gapped = pg.evaluate("""() => [...document.querySelectorAll('#panel .note.hasico')].filter(n => n.offsetParent).filter(n => { const kids = [...n.children].filter(c => !c.classList.contains('noteico')); if (!kids.length) return false;
                const nb = n.getBoundingClientRect(), last = kids.at(-1).getBoundingClientRect(), pad = parseFloat(getComputedStyle(n).paddingBottom) || 0; return nb.bottom - last.bottom - pad > 24; }).length""")
            if gapped: bad.append("%s-%s: %d note(s) with an empty band under the text (D62)" % (s, t, gapped))
            loose = pg.evaluate("""() => [...document.querySelectorAll('#panel .note.hasico')].filter(n => [...n.childNodes].filter(c => (c.nodeType === 3 && c.textContent.trim()) || (c.nodeType === 1 && !c.classList.contains('noteico') && getComputedStyle(c).display.startsWith('inline'))).length > 1).length""")
            if loose: bad.append("%s-%s: %d note(s) split into one line per link (D50)" % (s, t, loose))
            if info["ov"] > 1: bad.append("%s-%s overflows by %dpx" % (s, t, info["ov"]))
            f = [x for x in info["fails"] if x.split(":")[0] not in ALLOW]
            if f: bad.append("%s-%s self-check: %s" % (s, t, f))
            if errs: bad.append("%s-%s console: %s" % (s, t, errs[:3])); errs.clear()
        print("smoke %dpx %s: %d pages, %d negatives (%d caught), %d problems" % (width, scheme, len(rs), len(neg), len(neg) - len(missed), len(bad)))
        b.close()
    for x in bad[:60]: print("  -", x)
    return not bad


if __name__ == "__main__":
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 1280
    sc = sys.argv[2] if len(sys.argv) > 2 else "light"
    sys.exit(0 if main(w, sc) else 1)
