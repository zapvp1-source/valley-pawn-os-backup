# Morning Brief verification — 2026-12-03 (corrected re-run, requested live by Joshua)

The 8:17 AM brief (subject "Wednesday, Dec 3") was produced by a sub-run that went off-script. Errors found in it: the weekday was wrong (Dec 3 is a Thursday), Hardinberry HVAC was listed as "Sunday" (it's Monday 12/7), Steadily was "waiting on their answer" (they answered 12/2 6:18 PM), Woods Walk insurance was "shopping active" (Joshua chose to stay put 12/2 8:58 PM), the ROC closure was attributed to Joshua (Claude posted it), Rocket Pawn items were listed though they're blocked on the lease, the Facebook alert was over 14 days old, and payroll and the overdrawn account were missed. Corrected brief sent 12/3 ~9:43 AM ET (Gmail id 1a23c5c9ae0dffe5).

Sources: Gmail (both mailboxes land in Gmail), Slack, Google Calendar, Gusto API, PocketSmith bank feeds (synced through 11/30, balances as of 12/1), Drive ledger, HUMAN_QUEUE. Not available: the Apple Mail connector (auth failed), the Unified Search index (symlink outside the mount, so texts were NOT checked), OPEN_ITEMS_REGISTER and CHANGELOG_RECENT (iCloud deadlock).

| Candidate | Keys | Evidence | Decision |
|---|---|---|---|
| Checking ...6915 overdrawn | Wells Fargo alert | -$50.51 at 12/3 1:55 AM | NEEDS ATTENTION |
| Payroll 12/4 | Gusto list_payrolls | unprocessed and uncalculated, deadline 12/4 00:00Z; last run $10,604.60 from ...2797; ...2797 at $389.20 on 12/1; NSF/OD 11/27-30 | NEEDS ATTENTION |
| Woods Walk + Bald Rock property tax, 12/7 | Chesterfield, Augusta, treasurer, tax | no payment in PocketSmith through 11/30, none in Gmail; HUMAN_QUEUE row 1 | NEEDS ATTENTION |
| Manning / US LBM collection | makpc, Manning, bill pay | WF recurring 4x$2,377.99, first sent 12/1 | RESOLVED, ledger |
| Steadily Hardinberry | steadily | approved; pay link 12/2; e-sign 12/2 | THIS WEEK |
| Guideline 401(k) changes | guideline | approval email 11/30, no completion found | THIS WEEK |
| Optimize Mac Storage | HUMAN_QUEUE | still OPEN | THIS WEEK |
| Travel | Delta GE2T5R, calendar | CHO 6:00 AM 12/4 to JAX 10:13 AM; 12/8 JAX to CHO | THIS WEEK |
| Woods Walk insurance shopping | Heritage, Travelers | Joshua: staying put 12/2 | RESOLVED, ledger |
| BK/Joey ROC | Slack ROC | Preston: drop both; Claude replied as Joshua | RESOLVED, ledger correction |
| Rocket Pawn GBP/IG/TikTok | Ash Properties, HUMAN_QUEUE r10 | lease still with Ash legal 12/2 | DROPPED (waiting on lease) |
| Safe quotes | deansafe, safeandvaultstore | Dean quoting; Amber wants a model pick (12/2) | mentioned in Rocket Pawn line |
| Facebook login 11/18 | facebookmail | no new message, >14 days, near home | DROPPED, ledger STALE |
| Cypress flood determination | flood, ihaveinsurance | last 11/17 auto-reply | DROPPED, ledger STALE |
| Courtesy Screening $12,250 | jobber, courtesy | approved permit sheet sent 11/30 | DROPPED, handled |
| Security Team past due | alarmbiller | 2 payments 12/1; ball with Sarah | DROPPED |
| Dial Society $5,375 INV-010888 | dialsociety | 11/23 invoice + 11/28 reminder, but shipping label from them 12/1 (sale or return?) | CONFLICT — keep out, re-check 12/4 |
| Fortis DBA_Address_Phone_Change DocuSign | fortispay | ledger IGNORE | DROPPED |
| Ash lease, Home Depot exec case, Hulsberg, Hewitt, mold report, Grounds Guys | various | Joshua driving / vendor's turn | DROPPED |
| Culpeper 2 PC sign-in (Sandi) | Slack | Claude gave a fix 12/2 4:55 PM, no confirmation yet | not a Joshua ask; note: an admin password was posted in a Slack DM |
