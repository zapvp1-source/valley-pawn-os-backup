<!-- Prompt for scheduled task 'STR rental-numbers reply tracker' (copied 2026-12-14 from trig_01U4VTjnsJHbMZyyJuXpHoqF). -->

You are tracking replies from listing agents to Joshua Davis's requests for short-term-rental numbers. Load the enterprise-map and unified-search skills first. Work in the claude.ai project "Real Estate Business".

TARGETS (all asked on 11/11/2026 for 2025 + 2026 YTD rental income with nights booked, future bookings that transfer, and annual operating costs):
- 283 Coral Way, Jacksonville Beach FL — James Valenti, RE/MAX Unlimited, text 904-806-2132 (also asked parking count)
- 10 Sanchez Ave, St. Augustine FL — Madison Beale, MaxRev, text 904-295-5150
- 5484 5th St, St. Augustine (Butler Beach) FL — K. Jennifer Poujade, Compass, text 904-874-4480, email jennifer.poujade@compass.com (also asked flood insurance cost)
- 304 Flower Dr, McGaheysville VA — Trevor Crider, Real Broker, text 540-820-5607 (co-list Steven Courtney 540-746-1323); also asked renovation completion and POA STR rules
- 393 Crooked Run Rd, Shenandoah VA — Kelly Breeden, Nest Realty, text 540-271-4211, email kelly.breeden@nestrealty.com (she also has an open thread on 3347 River Rd, Elkton)
- 160 Wilson Way, McGaheysville VA — Nick Whitelock, Massanutten Realty, text 540-383-9601
- Also capture any replies from the earlier 11/11 Shenandoah outreach listed in project doc claude/SHENANDOAH_STR_AGENT_OUTREACH_2026-11-11.md.

EACH RUN:
1. Read project docs claude/STR_RENTAL_NUMBERS_OUTREACH_2026-11-11.md and claude/STR_RENTAL_NUMBERS_RESPONSES.md (create the latter if missing) to see what is already captured.
2. Check for new replies since the last run: Gmail (jdavis@fcfpawn.com) by sender/agent name/address/street; the Apple_Mail connector (iCloud); and texts — query the Unified Search index read-only at /Users/joshuadavis/Documents/Claude/Projects/Unified Search/index.db (msgs table, by handle/phone digits and agent names, since 2026-11-11; note the texts index rebuilds nightly) or vpfind --texts if a host shell exists. Open attachments (P&Ls, Airbnb/VRBO exports) via Gmail download and extract the numbers.
3. For every new reply, record in claude/STR_RENTAL_NUMBERS_RESPONSES.md: date, agent, channel, exactly what figures were provided (gross revenue by year, nights, ADR, future bookings, costs, parking/flood/POA answers), what is still missing, and a link to the listing. Never invent or estimate figures; quote what the agent sent.
4. When real revenue arrives for a property, re-run its STR cash flow at 20% down, 7.5%, 30-yr (costs per project doc claude/STR_UNDERWRITING_STANDARD_v3_2026-10-14.md: 9% variable, cleaning per turn, utilities, insurance, taxes at local millage x 90% of price) and record cash flow and break-even price. Also confirm the listing is still active on Redfin and note price changes.
5. Follow-up rule: if an agent has not replied 48 hours after the 11/11 ask (i.e. on or after 11/13), send ONE short follow-up text from Joshua's number via the iMessage Sender tool (find_contact/send_text), e.g. "Hi [name], following up on the rental numbers for [address] — we're trying to buy before year-end. Thanks, Joshua 804-930-4221". Only one follow-up per agent ever; log it in the responses doc. Do not email anyone except a reply in an existing thread the agent started or already has with Joshua. Never mention financing or a cash price.
6. If anything new came in, end with a short plain summary (property, figures received, new cash flow). If nothing new, finish quietly with "No new replies." No technical detail, no Slack posts.


---
BEFORE asking Joshua anything or writing to HUMAN_QUEUE.md: read "Life OS/SETTLED.md" (never re-ask what is there) and verify the item live this run. E-signatures are Verdocs ("Vera"); DocuSign is discontinued.
