import json, sys

path = sys.argv[1]
with open(path) as f:
    data = json.load(f)

p = data['policies'][12]
assert p['id'] == 'RE-HARDINBERRY-LL'

p['policy_number'] = "SP3-TN-34499700-00 (NEW policy - DP-3 single-family rewrite, bound; supersedes OB3-TN-22196824-02 renewal which did not take effect)"
p['carrier'] = "Steadily-affiliated carrier (not restated in 12/2 emails; confirm carrier name on declarations once pulled - prior rewrite was Obsidian Insurance Company)"
p['term_start'] = "2027-01-09"
p['term_end'] = "2028-01-09"
p['renewal_date'] = "2027-01-09"
p['premium_annual'] = 1631.00
p['premium_notes'] = ("DP-3 single-family rewrite BOUND. Underwriting approved 12/2/2026 ET (Jason Mulkey, thread 1a0cb628a878111e): "
    "$300,000 premises liability, $10,000 general / $10,000 wind & hail deductibles, effective 1/9/2027, total $1,631.00 (matches Joshua's 11/30 bind instruction). "
    "Invoice INV_01M8VT56CZGB370C9JDXD51FWP for $186.50 due 1/9/2027; Joshua asked 'how do we pay?' 12/2 10:46am and was told to use the Pay Online link in the invoice. "
    "Steadily/Braintree payment confirmation (separate email, thread 1a237ab0101f3d20) shows $186.50 processed 12/2/2026 via DUPONT COMMUNITY CREDIT UNION account x0951 (NOT the Amex x2003 used for the prior policy - payment method changed), policy number SP3-TN-34499700-00, payment schedule Monthly/Autopay. "
    "$186.50 does not cleanly divide into the $1,631 annual total (ratio ~8.74) - likely a financed/monthly-installment plan rather than 1/12 of the total; not enough information in these emails to reconcile exactly - flagged as open issue, do not assume.")
p['payment_method'] = "DUPONT COMMUNITY CREDIT UNION account x0951, via Steadily/Braintree, Monthly Autopay (changed from Amex x2003 used on the prior OB3 policy)"
p['key_limits'] = {
    "form": "DP-3 (Dwelling Special Form), single-family rewrite (replaces walls-in condo-style form) - CORRECTS the 2026-09 under-coverage issue",
    "premises_liability": "300,000 per occurrence",
    "deductibles_general": 10000,
    "deductibles_wind_hail": 10000,
    "note": "Dwelling limit, personal property, loss-of-rents and other sublimits NOT stated in the 12/2 underwriting-approval/invoice/signature emails - pull the bound declarations page from the Steadily portal once signed to fill these in. Do not carry forward the old $105,000 walls-in dwelling limit from OB3-TN-22196824-02 - this is a different form."
}
p['deductibles'] = {"general": 10000, "wind_hail": 10000}
p['documents'].append(
    "Gmail thread 1a0cb628a878111e (2026-12-02): Jason Mulkey/Steadily confirms Underwriting approved the rewrite, sends invoice INV_01M8VT56CZGB370C9JDXD51FWP ($186.50, due 1/9/2027); Joshua asks how to pay (10:46am), Jason replies to use the Pay Online link in the invoice (1:18pm)."
)
p['documents'].append(
    "Gmail (2026-12-02, thread 1a237aa1a61d7d1b): Steadily 'Signature needed to confirm coverage for 148 Hardinberry St' - new policy SP3-TN-34499700-00 issued, effective 1/9/2027, Monthly/Autopay - Sign Now link sent to zapvp1@me.com. NOT YET SIGNED as of this run."
)
p['documents'].append(
    "Gmail (2026-12-02, thread 1a237ab0101f3d20): Steadily payment confirmation - $186.50 processing via DUPONT COMMUNITY CREDIT UNION x0951, policy SP3-TN-34499700-00, named insured Joshua Davis, property 148 Hardinberry St."
)
p['status'] = ("BOUND, pending Joshua's e-signature. Underwriting approved the $300K/$10K-$10K DP-3 single-family rewrite 2026-12-02; invoice "
    "$186.50 paid same day via DCCU x0951. Steadily sent a signature request to zapvp1@me.com the same day (Sign Now link, thread 1a237aa1a61d7d1b) - "
    "email states 'If we do not receive your signature, your policy may be cancelled.' SIGNATURE NOT YET COMPLETED as of this run (2026-12-03) - this is "
    "Joshua's own attestation and can only be signed by him.")
p['open_issues'] = [
    "ACTION NEEDED (Joshua only - e-signature): sign the Steadily policy documents for SP3-TN-34499700-00 via the Sign Now link sent 12/2/2026 to zapvp1@me.com (thread 1a237aa1a61d7d1b) before coverage risks cancellation. No hard deadline stated in the email beyond 'may be cancelled' if unsigned.",
    "Pull the bound declarations page from the Steadily portal once signed - dwelling limit, personal property, and other sublimits for the new DP-3 form are not yet in this registry.",
    "Confirm whether Hillary D. Holmes is carried as an additional named insured on the NEW SP3 policy - she was added to an earlier version of this rewrite per Steadily's 2026-09-23 reply, but the 12/2 documents only name Joshua Davis.",
    "Payment method changed from Amex x2003 to DCCU account x0951 - confirm this was intentional and not a Steadily/Braintree default-method mix-up.",
    "Confirm from the HOA CC&Rs whether the association's master policy covers any part of the attached structure (party walls/roof).",
    "Named insured currently Joshua Davis only; deed is Hillary D. Holmes AND Joshua Christian Davis; intended entity is Farming Infinity Tennessee LLC (Hillary's) but title has not moved - do not change to the LLC until the deed records.",
    "No umbrella (tracked separately under the umbrella architecture open items)."
]
p['last_verified'] = "2026-12-03"
p['source'] = "insurance-inbox-watch run 2026-12-03 (Gmail threads 1a0cb628a878111e, 1a237aa1a61d7d1b, 1a237ab0101f3d20)"

with open(path, 'w') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print("OK - updated RE-HARDINBERRY-LL")
