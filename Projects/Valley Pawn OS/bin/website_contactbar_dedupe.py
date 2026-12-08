#!/usr/bin/env python3
"""website_contactbar_dedupe.py [--apply]
2026-12-07 website audit fix: the sticky contact bar (assembler//footer template part, VP-CONTACT-BAR block)
sends its own gtag phone_click / directions_click AND the sitewide HFCM snippet #1 fires on the same tel:/maps
tap, so bar calls were counted twice in GA4. The bar now sends only sms_click itself (snippet #1 does not cover
sms:). Two one-line edits; everything else in the footer untouched. Backup of the full footer:
Website/AUDIT_2026-12-07/backups_pre/assembler__footer.json. Dry run by default; --apply writes + verifies live.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / "Documents/Claude/Projects/Website/analytics/bin"))
from wp_client import WP  # noqa: E402

BK = Path.home() / "Documents/Claude/Projects/Website/AUDIT_2026-12-07/backups_pre"; BK.mkdir(parents=True, exist_ok=True)
TP = "/wp/v2/template-parts/assembler//footer"

OLD1 = """      a.addEventListener('click',function(){
        ev(kind==='call'?'phone_click':(kind==='text'?'sms_click':'directions_click'),
           {store:s.k,source:'contact_bar_sheet'});
        closeSheet();
      });"""
NEW1 = """      a.addEventListener('click',function(){
        // tel: and maps taps are counted once by the sitewide lead snippet; the bar only reports sms (2026-12-07)
        if(kind==='text') ev('sms_click',{store:s.k,source:'contact_bar_sheet'});
        closeSheet();
      });"""
OLD2 = """      if(!ctx){ e.preventDefault(); openSheet(kind); return; }
      ev(kind==='call'?'phone_click':(kind==='text'?'sms_click':'directions_click'),
         {store:ctx.k,source:'contact_bar'});"""
NEW2 = """      if(!ctx){ e.preventDefault(); openSheet(kind); return; }
      // tel: and maps taps are counted once by the sitewide lead snippet; the bar only reports sms (2026-12-07)
      if(kind==='text') ev('sms_click',{store:ctx.k,source:'contact_bar'});"""

def main():
    apply = "--apply" in sys.argv
    wp = WP()
    st, j = wp.get_json(TP + "?context=edit")
    if st != 200 or not isinstance(j, dict):
        print("GET footer failed", st); return 1
    raw = j["content"]["raw"]
    (BK / "assembler__footer.json").write_text(json.dumps(j, indent=1))
    if "the bar only reports sms" in raw:
        print("already applied"); return 0
    n1, n2 = raw.count(OLD1), raw.count(OLD2)
    print("matches:", n1, n2, "| footer chars:", len(raw))
    if n1 != 1 or n2 != 1:
        print("ABORT: expected exactly one match each"); return 2
    new = raw.replace(OLD1, NEW1).replace(OLD2, NEW2)
    (BK / "assembler__footer.NEW.html").write_text(new)
    if not apply:
        print("dry run ok"); return 0
    payload = json.dumps({"content": new}).encode()
    st, body = wp._req(TP, method="POST", data=payload, headers={"Content-Type": "application/json"})
    print("POST", st, body[:160])
    if st != 200: return 3
    ok, _ = wp.wait_live("/locations/roanoke/", lambda h: "the bar only reports sms" in h and h.count("source:'contact_bar'") >= 1)
    print("live verified:", ok)
    return 0 if ok else 4

if __name__ == "__main__":
    sys.exit(main())
