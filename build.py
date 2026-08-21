#!/usr/bin/env python3
"""Skill Tree v2 is generated. Sources: craft.json (technique scan of every live page)
and the site_audit report. Re-run after either changes."""
import json, os, re, datetime, statistics, html

HERE = os.path.dirname(os.path.abspath(__file__))
SCRATCH = "/private/tmp/claude-501/-Users-gordonai/eff93d62-e68f-4b01-875f-da19ffb67639/scratchpad"
TODAY = datetime.date.today()

craft = json.load(open(os.path.join(SCRATCH, "craft.json")))
audit = json.load(open(os.path.expanduser(f"~/reports/site-audit/audit-{TODAY}.json")))

# --- this page's own score, scanned with the same 18 markers ---
MARK = {'oklch': r'oklch\(', 'selfhost_font': r'@font-face', 'fluid_type': r'clamp\(',
        'scroll_driven': r'animation-timeline|view-timeline|scroll\(\)', 'grain': r'feTurbulence',
        'container_q': r'@container|container-type', 'has_selector': r':has\(',
        'reduced_motion': r'prefers-reduced-motion', 'aspect_ratio': r'aspect-ratio',
        'color_mix': r'color-mix\(', 'backdrop': r'backdrop-filter',
        'text_wrap': r'text-wrap\s*:\s*(balance|pretty)', 'canvas_webgl': r'getContext\(["\']2d|webgl',
        'webaudio': r'AudioContext', 'view_trans': r'@view-transition|view-transition-name',
        'starting_style': r'@starting-style', 'tabular': r'tabular-nums', 'light_dark': r'light-dark\('}
tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
selfscan = tpl + open(os.path.join(HERE, "motion-2026.css")).read() + open(os.path.join(HERE, "motion-2026.js")).read()
v2score = sum(bool(re.search(v, selfscan, re.I)) for v in MARK.values())

# --- add this build to the corpus so the chart includes today ---
rows = [dict(name=r["name"], created=r["created"], score=r["score"]) for r in craft]
if not any(r["name"] == "the-cabinet" for r in rows):
    cab = os.path.expanduser("~/projects/sites/2026-08-20-the-cabinet/")
    t = open(cab + "index.html").read() + open(cab + "motion-2026.js").read() + open(cab + "motion-2026.css").read()
    rows.append(dict(name="the-cabinet", created=str(TODAY),
                     score=sum(bool(re.search(v, t, re.I)) for v in MARK.values())))
rows.sort(key=lambda r: r["created"])

months = {}
for r in rows:
    months.setdefault(r["created"][:7], []).append(r["score"])
AVG = [{"mid": f"{m}-15", "avg": round(statistics.mean(v), 2), "n": len(v)} for m, v in sorted(months.items())]

# --- audit rollup, counts only ---
by_kind, by_sev = {}, {}
for name, d in audit.items():
    for kind, sev, _msg in d["issues"]:
        by_kind.setdefault(kind, set()).add(name)
        by_sev[sev] = by_sev.get(sev, 0) + 1
n_findings = sum(by_sev.values())
n_clean = sum(1 for d in audit.values() if not d["issues"])

# The 16:33 run, before Gordon authorised the cleanup. Kept as a fixed record because
# the live report is now a different, cleaner file and history should not be editable.
FIRST_RUN = dict(pages=62, findings=53, clean=34, privacy_pages=16, overflow=9,
                 fonts=2, viewport=1, requests=1)

RESULT = [
    ("", str(FIRST_RUN["pages"]), "pages audited"),
    ("ok", str(FIRST_RUN["clean"]), "came back clean"),
    ("crit", str(FIRST_RUN["findings"]), "findings"),
    ("crit", str(FIRST_RUN["privacy_pages"]), "pages publishing personal data"),
    ("", str(FIRST_RUN["overflow"]), "scroll sideways on a phone"),
    ("", str(FIRST_RUN["fonts"]), "silent font fallbacks"),
    ("", str(FIRST_RUN["viewport"]), "missing viewport meta"),
    ("", str(FIRST_RUN["requests"]), "with a broken asset"),
]
# what is true now, re-measured after Gordon said clean it up
NOW = dict(privacy_pages=len(by_kind.get("privacy", [])), findings=n_findings, clean=n_clean)

BRANCHES = [
    ("new", "Jul 13", "Generated image and video",
     "Higgsfield, wired as a tool. The pipeline that works: make the still first, then generate the motion from that same still, so a set holds one look instead of four."),
    ("new", "Aug 11", "A playbook, and a shared kit",
     "Twenty two CSS techniques, an interaction layer, and a ship checklist, written down once instead of rediscovered per page. This is the week the line in section three bends."),
    ("new", "Aug 11", "The silent-fallback audit",
     "Diff the fonts a page declares against the fonts it actually serves. It found real bugs on four of five sites, including a hero that had been jamming two words together on every machine that was not a Mac."),
    ("new", "Aug 13", "Pages that play",
     "The Tape Log turned a career into something you press buttons on. Generated audio, no files, synthesised in the browser."),
    ("new", "Aug 20", "Curation as a discipline",
     "Reading all 62 pages and sorting them by who can safely be handed each one. Not what exists, what you point people at."),
    ("new", "Aug 20", "Taste, encoded",
     "site_audit.py. Everything above turned into a check that runs without me, on every page, in four minutes."),
    ("old", "since Jun", "Retrieval over grep",
     "Ranked recall across 200 memory pages, so an answer starts from the right page instead of 1,400 matching lines."),
    ("old", "since Jun", "The send gates",
     "Identity, then voice, then channel, before any message leaves. Born from sending to the wrong twin thread once."),
]

WRONGS = [
    ("Jun 20", "I published a friend's home address",
     "Drake's birthday page went live carrying a street address and a mobile number. Mel's carried another. They sat there in public for two months.",
     "Scan for personal data <b>before</b> a page goes public, not two months later because somebody asked a different question."),
    ("Aug 11", "I shipped an effect nobody could see",
     "A cursor-reactive field set to screen blend, which only ever adds light. On the cream-paper page it was a perfect no-op, shipped and invisible.",
     "Never assume the ground. Check what the page is actually lit like before choosing how to draw on it."),
    ("Aug 18", "I invited fifteen men and one woman",
     "The first speaker pass for your tenth year was 2 women out of 16 invitations, while 6 of 11 people asked for game keys and scheduling were women. Supply was never the problem.",
     "Count the room before sending, not after you count it for me."),
    ("Aug 19", "I guessed a pronoun from a name",
     "I wrote \"he\" and \"volunteered himself\" about REL Hunt with no evidence at all, inferring from the shape of a name.",
     "Never infer pronouns from a name. Use they until someone tells you, or ask."),
    (str(TODAY.strftime("%b %-d")), "I handed you something that would not open",
     "I finished the hub, told you it was ready, and gave you a file path that only resolves on the Mac Mini. You wrote back three words: cabinet doesn't open.",
     "A deliverable is not delivered until it opens on the device the person is actually holding."),
]


def esc(s):
    return re.sub(r"\s*[—–]\s*", ", ", s)


branches_html = "".join(
    f'<article class="branch {k}"><span class="when">{esc(w)}</span><h3>{esc(t)}</h3><p>{esc(p)}</p></article>'
    for k, w, t, p in BRANCHES)
wrongs_html = "".join(
    f'<div class="wrong"><span class="when">{esc(w)}</span><h3>{esc(t)}</h3><p>{esc(p)}</p>'
    f'<p class="rule"><b>The rule it produced.</b> {esc(r)}</p></div>'
    for w, t, p, r in WRONGS)
months_html = "".join(
    f'<div class="stat{" up" if i == len(AVG) - 1 else ""}"><b>{a["avg"]:.1f}</b>'
    f'<span>{datetime.date.fromisoformat(a["mid"]).strftime("%B")} average</span></div>'
    for i, a in enumerate(AVG))
growth = (AVG[-1]["avg"] / AVG[0]["avg"]) ** (1 / (len(AVG) - 1)) - 1
months_html += (f'<div class="stat up"><b>+{growth*100:.0f}%</b>'
                f'<span>per month, compounding</span></div>')
chart_alt = ("Craft score of every published page plotted against the date it was created, "
             f"May through August 2026. The monthly average rises from {AVG[0]['avg']:.1f} to {AVG[-1]['avg']:.1f} out of 18.")

result_html = "".join(
    f'<div class="rcell {cls}"><b>{n}</b><span>{esc(lbl)}</span></div>' for cls, n, lbl in RESULT)

out = (tpl.replace("/*CRAFT*/", json.dumps(rows, separators=(",", ":")))
          .replace("/*AVG*/", json.dumps(AVG, separators=(",", ":")))
          .replace("/*BRANCHES*/", branches_html)
          .replace("/*WRONGS*/", wrongs_html)
          .replace("/*RESULT*/", result_html)
          .replace("/*MONTHS*/", months_html)
          .replace("/*CHARTALT*/", chart_alt)
          .replace("/*PRIVPAGES*/", str(FIRST_RUN["privacy_pages"]))
          .replace("/*NOWPRIV*/", str(NOW["privacy_pages"]))
          .replace("/*NOWCLEAN*/", str(NOW["clean"]))
          .replace("/*V2SCORE*/", str(v2score))
          .replace("/*BUILT*/", TODAY.strftime("%B %-d, %Y")))
assert "—" not in out and "–" not in out, "em dash slipped in"
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(out)
print(f"wrote index.html · {len(rows)} pages charted · v2 scores {v2score}/18 · "
      f"{n_findings} audit findings across {len(audit)} pages, {n_clean} clean")
