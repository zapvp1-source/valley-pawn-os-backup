"""Issue FINAL Handbook v2026.9 + P&P v2026.10 for the Dec 1 2026 Policy Day (approved: Joshua 11/26 delegated to Preston; Preston 11/27).
Copies the approved drafts; only the DRAFT labels change. Drafts left untouched."""
import docx, os, re, shutil, subprocess, sys, tempfile
HR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def setp(p, new):
    rs = p.runs
    rs[0].text = new
    for r in rs[1:]: r.text = ""
jobs = []
# P&P
d = docx.Document(os.path.join(HR, "_drafts_2026-12", "DRAFT_PP_v2026.10_rev2_for_Policy_Day.docx"))
P = d.paragraphs
assert P[5].text.startswith("Version 2026.10 — DRAFT"); setp(P[5], "Version 2026.10 — FINAL")
assert P[9].text.startswith("Version 2026.10 DRAFT"); setp(P[9], "Version 2026.10 FINAL — issued on the December 1, 2026 Policy Day. Supersedes all prior versions of this manual and all standalone Slack and Gusto policy documents consolidated into it. Items held pending answers are unchanged from v2026.9.")
assert P[11].text.startswith("Prepared: July 8, 2026"); setp(P[11], "Prepared: July 8, 2026  ·  Updated: November 28, 2026 (v2026.10)  ·  Effective December 1, 2026")
assert "(draft, November 22, 2026)" in P[19].text
for r in P[19].runs: r.text = r.text.replace("(draft, November 22, 2026)", "(December 1, 2026)")
assert "(draft, November 22, 2026)" not in P[19].text
jobs.append((d, "Valley_Pawn_PP_Manual_v2026.10_FINAL"))
# Handbook
h = docx.Document(os.path.join(HR, "Employee_Handbook_v2026.9_DRAFT.docx"))
assert h.paragraphs[1].text.startswith("Version 2026.9 DRAFT")
setp(h.paragraphs[1], "Version 2026.9 — Full Circle Finance Inc DBA Valley Pawn — Effective December 1, 2026")
jobs.append((h, "Employee_Handbook_v2026.9_FINAL"))
tmp = tempfile.mkdtemp()
for doc, name in jobs:
    for pth in [os.path.join(HR, name + ".docx"), os.path.join(HR, name + ".pdf")]:
        if os.path.exists(pth): sys.exit("exists, refusing to overwrite: " + pth)
    src = os.path.join(tmp, name + ".docx"); doc.save(src)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", tmp, src], check=True, capture_output=True, timeout=170)
    shutil.copy2(src, os.path.join(HR, name + ".docx")); shutil.copy2(os.path.join(tmp, name + ".pdf"), os.path.join(HR, name + ".pdf"))
    print("wrote", name)
