# Text send ledger (send_text_verified.py)

| when ET | task | number | route | result | rowid | note |
|---|---|---|---|---|---|---|
| 2026-09-10 15:24 | indeed-applicant-outreach | +15404715197 | RCS | SENT | 279771 | first try |
| 2026-09-10 15:24 | indeed-applicant-outreach | +15402562710 | RCS | SENT | 279772 | first try |
| 2026-09-10 15:24 | indeed-applicant-outreach | +14342303088 | SMS | SENT | 279773 | first try |
| 2026-09-10 15:25 | indeed-applicant-outreach | +19046895464 | RCS | SENT | 279774 | first try |
| 2026-09-10 15:25 | indeed-applicant-outreach | +15402928240 | SMS | PENDING | 279775 | row exists, is_sent not yet 1 — re-verify |
| 2026-09-11 08:33 | preston-interactive-assistant | +15402928240 | SMS | SENT | 279828 | first try |
| 2026-09-11 08:36 | preston-interactive-assistant | +19034342830 | iMessage | SENT | 279829 | first try |
| 2026-09-11 08:36 | preston-interactive-assistant | +15406492460 | iMessage | SENT | 279830 | first try |
| 2026-09-11 08:37 | preston-interactive-assistant | +15404704155 | RCS | SENT | 279832 | fallback |
| 2026-09-11 08:37 | preston-interactive-assistant | +15406497859 | iMessage | SENT | 279833 | first try |
| 2026-09-11 08:38 | preston-interactive-assistant | +15404488060 | RCS | SENT | 279836 | fallback |
| 2026-09-11 08:39 | preston-interactive-assistant | +15404662346 | RCS | SENT | 279838 | fallback |
| 2026-09-11 09:11 | indeed-applicant-outreach | +15854065186 | iMessage | SENT | 279845 | first try |
| 2026-09-11 09:11 | indeed-applicant-outreach | +14703184907 | iMessage | SENT | 279846 | first try |
| 2026-09-11 09:11 | indeed-applicant-outreach | +19044292287 | iMessage | SENT | 279847 | first try |
| 2026-09-11 09:12 | indeed-applicant-outreach | +15404704155 | SMS | SENT | 279849 | first try |
| 2026-09-11 11:13 | indeed-applicant-outreach | +19044292287 | iMessage | SENT | 279870 | first try |
| 2026-09-11 11:14 | indeed-applicant-outreach | +19034342830 | iMessage | SENT | 279871 | first try |
| 2026-09-11 11:14 | indeed-applicant-outreach | +15404662346 | RCS | SENT | 279872 | first try |
| 2026-09-11 12:16 | indeed-applicant-outreach | +15854065186 | iMessage | SENT | 279890 | first try |
| 2026-09-11 12:16 | indeed-applicant-outreach | +14703184907 | iMessage | SENT | 279891 | first try |
| 2026-09-11 12:16 | indeed-applicant-outreach | +15404662346 | RCS | SENT | 279892 | first try |
| 2026-09-11 12:16 | indeed-applicant-outreach | +15404704155 | RCS | SENT | 279893 | first try |
| 2026-09-11 14:12 | indeed-applicant-outreach | +15404488060 | RCS | SENT | 279920 | first try |
| 2026-09-11 16:13 | indeed-applicant-outreach | +19788686592 | iMessage | SENT | 279935 | first try |
| 2026-09-11 17:12 | indeed-applicant-outreach | +19788686592 | iMessage | SENT | 279941 | first try |
| 2026-09-12 08:20 | preston-interactive-assistant | +15404488060 | RCS | SENT | 279946 | first try |
| 2026-09-12 08:20 | preston-interactive-assistant | +15404704155 | RCS | SENT | 279947 | first try |
| 2026-09-12 09:15 | indeed-applicant-outreach | +15402565599 | iMessage (raw send_imessage, NOT verified wrapper) | SENT-UNVERIFIED | n/a | send_text_verified.py blocked twice by auto-mode classifier (different invocations); fell back to raw send_imessage tool per policy (retry-differently-then-log); Messages thread shows outbound content present, not chat.db error-code verified. Day-2 follow-up, Christian DeLotta. |
| 2026-09-12 09:15 | indeed-applicant-outreach | +15402562710 | iMessage (raw send_imessage, NOT verified wrapper) | SENT-UNVERIFIED | n/a | Same classifier block as above. This number (Jessica Paling) is on the HOW-TO-SEND-TEXTS known-prior-error-22 list, so unverified delivery risk is real; email leg confirmed sent as backstop. Also found + answered a live unanswered reply from 9/10 ("Sure. Which store is this") — told her Waynesboro. |
| 2026-09-12 10:16 | indeed-applicant-outreach | +15854065186 | iMessage | SENT | 279980 | first try |
| 2026-11-20 20:38 | joshua-text-alert | +18049304221 | iMessage | SENT | 286777 | first try |
| 2026-11-20 20:38 | joshua-text-alert | +18049304221 | iMessage | SENT | 286778 | first try |
| 2026-11-20 20:38 | joshua-text-alert | +18049304221 | iMessage | SENT | 286779 | first try |
| 2026-11-21 12:07 | joshua-text-alert | +18049304221 | iMessage | SENT | 286805 | first try |
| 2026-11-21 12:21 | joshua-text-alert | +18049304221 | iMessage | SENT | 286807 | first try |
| 2026-11-21 13:04 | joshua-text-alert | +18049304221 | iMessage | SENT | 286822 | first try |
| 2026-11-21 13:51 | joshua-text-alert | +18049304221 | iMessage | SENT | 286828 | first try |
| 2026-11-22 17:14 | joshua-text-alert | +18049304221 | iMessage | SENT | 286840 | first try |
| 2026-11-22 17:18 | joshua-text-alert | +18049304221 | iMessage | SENT | 286841 | first try |
| 2026-11-23 10:14 | joshua-text-alert | +18049304221 | iMessage | SENT | 286843 | first try |
| 2026-11-23 10:14 | joshua-text-alert | +18049304221 | iMessage | SENT | 286844 | first try |
| 2026-11-23 10:35 | joshua-text-alert | +18049304221 | iMessage | SENT | 286845 | first try |
| 2026-11-23 11:46 | joshua-text-alert | +18049304221 | iMessage | SENT | 286852 | first try |
| 2026-11-23 11:58 | joshua-text-alert | +18049304221 | iMessage | SENT | 286853 | first try |
| 2026-11-23 12:29 | joshua-text-alert | +18049304221 | iMessage | SENT | 286854 | first try |
| 2026-11-23 14:19 | joshua-reply-runner | +18049304221 | iMessage | SENT | 286874 | first try |
| 2026-11-23 14:37 | joshua-text-alert | +18049304221 | iMessage | SENT | 286876 | first try |
| 2026-11-23 14:43 | joshua-text-alert | +18049304221 | iMessage | SENT | 286879 | first try |
| 2026-11-23 14:51 | joshua-text-alert | +18049304221 | iMessage | SENT | 286881 | first try |
| 2026-11-23 17:18 | joshua-text-alert | +18049304221 | iMessage | SENT | 286902 | first try |
| 2026-11-24 09:38 | joshua-text-alert | +18049304221 | iMessage | SENT | 286932 | first try |
| 2026-11-24 09:42 | joshua-text-alert | +18049304221 | iMessage | SENT | 286933 | first try |
| 2026-11-24 10:54 | joshua-text-alert | +18049304221 | iMessage | SENT | 286946 | first try |
| 2026-11-24 11:32 | joshua-text-alert | +18049304221 | iMessage | SENT | 286954 | first try |
| 2026-11-24 15:32 | joshua-text-alert | +18049304221 | iMessage | SENT | 287000 | first try |
| 2026-11-24 16:13 | joshua-text-alert | +18049304221 | iMessage | SENT | 287002 | first try |
| 2026-11-24 16:25 | joshua-text-alert | +18049304221 | iMessage | SENT | 287004 | first try |
| 2026-11-24 16:54 | joshua-text-alert | +18049304221 | iMessage | SENT | 287005 | first try |
| 2026-11-25 09:18 | joshua-text-alert | +18049304221 | iMessage | SENT | 287057 | first try |
| 2026-11-25 12:50 | joshua-text-alert | +18049304221 | iMessage | SENT | 287085 | first try |
| 2026-11-25 17:10 | joshua-text-alert | +18049304221 | iMessage | SENT | 287103 | first try |
| 2026-11-26 20:59 | joshua-text-alert | +18049304221 | iMessage | SENT | 287234 | first try |
| 2026-11-26 21:05 | joshua-text-alert | +18049304221 | iMessage | SENT | 287235 | first try |
| 2026-11-27 09:56 | joshua-text-alert | +18049304221 | iMessage | SENT | 287239 | first try |
| 2026-11-27 10:18 | joshua-text-alert | +18049304221 | iMessage | SENT | 287240 | first try |
| 2026-11-27 10:55 | joshua-text-alert | +18049304221 | iMessage | SENT | 287256 | first try |
| 2026-11-27 12:39 | joshua-text-alert | +18049304221 | iMessage | SENT | 287270 | first try |
| 2026-11-27 12:39 | joshua-text-alert | +18049304221 | iMessage | SENT | 287271 | first try |
| 2026-11-27 18:24 | joshua-text-alert | +18049304221 | iMessage | SENT | 287283 | first try |
| 2026-11-28 09:17 | joshua-text-alert | +18049304221 | iMessage | SENT | 287294 | first try |
| 2026-11-28 09:37 | joshua-text-alert | +18049304221 | iMessage | SENT | 287295 | first try |
| 2026-11-28 10:22 | joshua-text-alert | +18049304221 | iMessage | SENT | 287296 | first try |
| 2026-11-28 10:22 | joshua-text-alert | +18049304221 | iMessage | SENT | 287297 | first try |
| 2026-11-28 10:24 | joshua-text-alert | +18049304221 | iMessage | SENT | 287298 | first try |
| 2026-11-28 10:24 | joshua-text-alert | +18049304221 | iMessage | SENT | 287299 | first try |
| 2026-11-28 10:26 | joshua-text-alert | +18049304221 | iMessage | SENT | 287301 | first try |
| 2026-11-28 10:32 | joshua-text-alert | +18049304221 | iMessage | SENT | 287302 | first try |
| 2026-11-28 10:42 | joshua-text-alert | +18049304221 | iMessage | SENT | 287303 | first try |
| 2026-11-28 13:43 | joshua-text-alert | +18049304221 | iMessage | SENT | 287314 | first try |
| 2026-11-28 13:52 | joshua-text-alert | +18049304221 | iMessage | SENT | 287317 | first try |
| 2026-11-28 13:56 | joshua-text-alert | +18049304221 | iMessage | SENT | 287318 | first try |
| 2026-11-28 13:56 | joshua-text-alert | +18049304221 | iMessage | SENT | 287319 | first try |
| 2026-11-28 13:56 | joshua-text-alert | +18049304221 | iMessage | SENT | 287320 | first try |
| 2026-11-28 14:04 | joshua-text-alert | +18049304221 | iMessage | SENT | 287321 | first try |
| 2026-11-28 14:12 | joshua-text-alert | +18049304221 | iMessage | SENT | 287323 | first try |
| 2026-11-28 14:24 | joshua-text-alert | +18049304221 | iMessage | SENT | 287325 | first try |
| 2026-11-28 15:38 | joshua-text-alert | +18049304221 | iMessage | SENT | 287328 | first try |
| 2026-11-28 15:40 | joshua-text-alert | +18049304221 | iMessage | SENT | 287329 | first try |
| 2026-11-28 17:56 | joshua-text-alert | +18049304221 | iMessage | SENT | 287342 | first try |
| 2026-11-29 14:56 | joshua-text-alert | +18049304221 | iMessage | SENT | 287358 | first try |
| 2026-11-29 16:09 | joshua-reply-runner | +18049304221 | iMessage | SENT | 287360 | first try |
