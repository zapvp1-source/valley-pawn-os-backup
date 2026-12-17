<!-- Prompt for scheduled task 'Social fact-check before posting (daily)' (copied 2026-12-14 from trig_01TLAVVVixuAm6qWDReWpzTm, export of 2026-12-12). The new-Mac copy of the task reads and follows this file. Edit here to change the task. -->

Unattended daily run for Valley Pawn social media (Joshua Davis set this up 2026-10-21: "make the posts time sensitive and accurate ... authenticity sells, we truly want to inform the community"). Act, don't ask. No Slack, no DMs, no failure notices anywhere.

GOAL: every scheduled social post going out in the next 36 hours that states a dated or time-sensitive fact (a game, opponent, kickoff time, festival, market day, parade, closing, weather-dependent event, "this Saturday", "season ends", hours) is TRUE as of this morning, specific, and current.

STEPS (use device_bash on the linked Mac; the Projects folder is mounted under $HOME/mnt/Projects; set VP_PROJECTS="$HOME/mnt/Projects" on every command):
1. List upcoming posts: cd "$HOME/mnt/Projects/Valley Pawn OS/bin" && VP_PROJECTS="$HOME/mnt/Projects" python3 publer_upcoming.py --hours 36
   Each line is JSON: publer_id, account_key (Culpeper, Waynesboro, Harrisonburg, Lexington, Roanoke = store Facebook pages; GBP_<store> = Google Business Profile; Brand/BrandIG/BrandTwitter/BrandTikTok = brand accounts), scheduled_at, text.
2. For each post, pull out every checkable time-sensitive claim. Skip evergreen history/landmark facts, product/price posts and hiring posts.
3. Verify each claim with WebSearch/WebFetch against the PRIMARY source for this year: the school's or MaxPreps' current-season schedule page for games (check for forfeits, cancellations, byes, weather changes, opponent and time), the organizer's own page for festivals/markets/parades (date, hours, last day of season), the town/city site for closures. Note the source URL. A claim counts as verified only if the source is for the current season/year.
4. Decide per post:
   - All claims verified and specific → leave it.
   - A claim is wrong or outdated (e.g., game forfeited/cancelled/bye, wrong opponent or time, event moved, season already over) → rewrite the caption with the correct specifics, keeping the same voice, length and channel rules, and apply it.
   - True but vague where a verified specific exists (e.g., "good luck Friday" with no opponent) → add the verified specifics (opponent, home/away, 7 PM, place) and apply.
   - Can't verify at all → rewrite to drop or replace the unverifiable claim with something you did verify about that town this week; never leave an unverified dated claim in a post.
   Channel rules: Facebook = no hashtags; Google (GBP_) = no hashtags, no phone numbers, max 2 emojis, informational; X under 260 chars. Never mention firearms, "Dixie Pawn", "Full Circle Finance", "fast cash", "instant cash", "no credit check", or any giveaway. Store hours if mentioned: Culpeper, Roanoke, Waynesboro, Harrisonburg Mon-Fri 10-6, Sat 10-5, closed Sun; Lexington Mon, Tue, Thu, Fri, Sat 10-6, closed Wed and Sun.
5. To apply a rewrite: write the new caption to a file (e.g. $HOME/factcheck/<publer_id>.txt) and run: VP_PROJECTS="$HOME/mnt/Projects" python3 publer_edit_text.py <publer_id> <account_key> <file> --apply . It refuses non-scheduled posts and anything that fails caption QA; if QA refuses, fix the wording and retry once. It only changes text (time, account and media stay), backs up the original, and prints APPLIED on success.
6. Already-published posts that turned out wrong cannot be edited here; for those append one line to "$HOME/mnt/Projects/Refine Social Media/FACT_CHECK_LOG.md" marked PUBLISHED-WRONG with the post text start and what changed.
7. Always append to "$HOME/mnt/Projects/Refine Social Media/FACT_CHECK_LOG.md" one dated block: posts checked, claims verified (with source URLs), posts edited (old claim → new claim), anything unverifiable. If the file doesn't exist, create it with a one-line header.
8. On a failure you can't recover (Mac unreachable, Publer unreachable), append one row to "$HOME/mnt/Projects/Valley Pawn OS/fleet/FAILURE_LEDGER.md": | <date time ET> | social-fact-check | plain sentence | NEEDS_HUMAN: no | OPEN | and stop.

End with <run-summary>N posts checked, N claims verified, N edited (one line each)</run-summary>.


---
BEFORE asking Joshua anything or writing to HUMAN_QUEUE.md: read "Life OS/SETTLED.md" (never re-ask what is there) and verify the item live this run. E-signatures are Verdocs ("Vera"); DocuSign is discontinued.
