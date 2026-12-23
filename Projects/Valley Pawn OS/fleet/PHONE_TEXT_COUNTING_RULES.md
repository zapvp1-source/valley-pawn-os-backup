# Phone & text counting rules (Joshua, 2026-12-22) — the ONLY way these are counted

People are managed on these numbers. Before 12/22 the reports overstated missed calls, never-reached callers and
unanswered texts (Dec 14-20 said 0 called back, 19 never reached, 43 texts waiting; the truth was 23 rang out,
4 never reached, 3 texts unanswered). Any report, alert, dashboard or coaching number about missed calls, callbacks
or unanswered texts must use these rules, or say plainly that it does not.

1. Store = the store PHONE NUMBER (did in fleet/missed_call_text_config.json), never the extension.
2. An open-hours "missed" call is one of three:
   - caller hung up quickly: abandoned, total length 31 s or less. Not a store miss.
   - sent to overflow within seconds: overflowed, total length 35 s or less. Not charged to the store.
   - rang out: everything else. The only store-side miss. Show whether the store was already on another call.
3. Each missed caller is counted ONCE per store per week. Quick hang-ups are left out.
   Reached = the store called that number, or the caller got through later, or a staff text went out after the miss,
   or the customer came into the store afterwards (after-visit text). Report same day / later / never.
4. A text thread is unanswered ONLY if the customer's last message asks for something and none of these followed:
   a staff text, a staff call to or from that number, a recorded visit or purchase, a complete automated answer.
   Not unanswered: STOP, thanks/ok/tapbacks, "I'll be in today", a declined offer, vendor pitches, answered job seekers.
   An automated reply that says the team will text an offer / follow up does NOT close the thread.
   Every unanswered thread is listed with the message, the time and who closed it.
5. Staff text = sent by a named employee. Texts under the account owner's name or with no sender are automated.
6. Ring seconds come from the saved Zoom call path (week/call_paths.json), not from total length.
7. Calls that end at the phone menu are their own line; they never reached the store's phones.
8. Numbers are store-level. They do not identify a person. Not in the data: walk-ins, personal cell calls, who was on shift.

## Where the rules live in code (one place)
`bin/vp_phone_rules.py` holds the rules: the three-way miss split, who counts as staff, what is not a request, the
after-visit texts, and the judge that decides whether a customer message asked for something. Jobs import it; they do
not write their own version.

| Job | What it reports | On the shared rules since |
|---|---|---|
| call_week_grade.py — weekly Phone & Text Review (PDF, email, Vortex "never called back") | all of rules 1-8 | 2026-12-22 |
| call_week_email.py — Weekly Call Review email | reads the review's numbers | 2026-12-22 |
| texting_scorecard.py — daily scorecard to Joshua | misses split three ways; texts left 10+ min from the standardized tally | 2026-12-22 |
| chekkit_unanswered.py — morning counts to store staff + end-of-day follow-up | a flagged text counts only if it asked for something nobody answered in 10 min (staff text, staff call, staff note, complete automated answer all count as answered); store hours from the config | 2026-12-22 |
| zoom_missed_alert.py — call-back list in the missed-calls channel | "handled by text" now needs a text from a named employee (chekkit_api.text_status) | 2026-12-22 |
| missed_call_report.py — weekly missed-call-text report | "store answered" now needs a text from a named employee (chekkit_api.is_staff) | 2026-12-22 |

Deliberately NOT changed (they act on customers or staff queues, they do not report a count): chekkit_ai_responder.py,
account_answers_send_once.py, chekkit_ops.py (hands stale texts to the manager), ai_reply_audit.py, knowledge_harvest_monthly.py.
They still use chekkit_api.is_automated (text markers only). Moving them is a behaviour change for Joshua to approve.

The call-back list (zoom_missed_alert.py) still lists callers who hung up quickly: it is a work list for the store,
not a score.

Check: `call_week_grade.py --since 2026-12-14 --until 2026-12-20 --check` prints the table and exits 1 if the verified
Dec 14-20 numbers no longer come out. Spec: Call Analysis/weekly/WEEKLY_CUSTOMER_COMMS_AUDIT_SPEC.md, "Measurement rules
— verified 2026-12-22".
