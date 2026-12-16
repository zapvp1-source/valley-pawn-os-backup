import json
P='INSURANCE_REGISTRY.json'
d=json.load(open(P))
T='2026-12-15'
for p in d['policies']:
    if p['id']=='RE-WOODSWALK-LL':
        prior={k:p.get(k) for k in ('carrier','carrier_confirmed','program_or_mga','broker','policy_number','term_start','term_end','premium_annual','premium_notes','payment_method','key_limits','deductibles')}
        prior['ended']='Cancelled effective 2026-12-12, customer requested (Steadily "Confirmation of Policy Changes" 12/14/2026 thread 1a2766fd85586fd1; portal notice "Confirmation of Cancellation" 12/15/2026 00:22 UTC thread 1a27714b55e02e07). Unearned-premium refund details to follow from Steadily (not yet received).'
        p.setdefault('prior_policies',[]).append(prior)
        p['carrier']='Southlake Specialty Insurance Company (eligible non-admitted / surplus lines; VA Form SLB-9 - no VA guaranty fund protection)'
        p['carrier_confirmed']='Southlake Specialty Insurance Company, 1301 Solana Blvd Bldg 2 Suite 2100, Westlake TX 76262, (817) 865-5255 - from declarations issued 12/11/2026'
        p['program_or_mga']='Obie Insurance (surplus lines broker Aaron Letzeiser, VA lic 1252876, 167 N Green St Suite 1001 Chicago IL 60607)'
        p['broker']='JM Insurance Agency Partners - Patsy Pernia (Personal Lines, General Agency); Obie - Nick Van Bibber'
        p['broker_contact']='ppernia@jmpartners.com, (305) 445-5050 ext 4433 / d (786) 433-4433; Obie support@obieinsurance.com, (773) 820-7132; claims via app.obieinsurance.com'
        p['named_insured_on_policy']='Joshua Davis (individual; mailing 844 Cypress Crossing Trl; email on policy jdavis@fcfpawn.com)'
        p['policy_number']='K0274RE102385-00 (Southlake/Obie, bound 12/11/2026 - replaces Steadily SP3-VA-33470384-00, cancelled eff 12/12/2026)'
        p['term_start']='2026-12-12'; p['term_end']='2027-12-12'; p['renewal_date']='2027-12-12'
        p['premium_annual']=1268.21
        p['premium_notes']='From declarations (issued 12/11/2026): property & liability $1,162.00 + additional coverage $28.00 = subtotal $1,190.00; broker fee $50.00; state assessment $0.31; taxes (2.25%) $27.90; TOTAL $1,268.21. 25% minimum earned premium applies. SEPARATE: Trisura Specialty tenant legal liability (Legal Liability to Landlord, master policy TSITLL000154, customer evidence TL042547, $100,000 per occurrence tenant property damage liability, start 12/12/2026) billed at $8.50/unit/month plus taxes/fees - this is the ~$102 difference between the $1,370.21 and $1,268.21 quotes per Patsy 12/9.'
        p['payment_method']='Joshua stated he signed and paid 12/11/2026 (his email 12/14, thread 1a2231d247eb7e9e); payment method not shown on the documents'
        p['key_limits']={'form':'OB DP 01 01 Landlord Dwelling Policy + OB DP 04 10 Special Coverage (tenant-occupied investment property)','dwelling_A':393000,'other_structures_B':39300,'personal_property_C':20000,'loss_of_use_D':33000,'roof_loss_settlement':'Actual Cash Value (OB DP CW 23 - wind/hail losses to roof surfacing)','premises_liability_E':'500,000 per occurrence','medical_payments_F':'1,000 per person','water_backup_sump':10000,'home_sharing_host_activities':'Excluded','ordinance_or_law':39300,'loss_assessment':1000,'fire_department_service_charge':500,'tenant_legal_liability_separate':'100,000 per occurrence (Trisura TL042547)'}
        p['deductibles']={'all_other_perils':5000,'windstorm_hail':7860,'windstorm_hail_basis':'2% of dwelling'}
        p['mortgagee_or_AI']=[{'role':'Mortgagee','name':'None printed on the 12/11/2026 declarations'},{'role':'Additional Insured endorsement','name':'Form OB DP 02 40 03 22 is on the forms schedule, but no additional insured name is printed on the dec - confirm who (if anyone) it names'}]
        p['documents'].extend(['Life OS/Insurance/documents/woods-walk/07_southlake-K0274RE102385-00-declarations-2026-12-12.pdf (from Patsy Pernia 12/14/2026, thread 1a2231d247eb7e9e msg 1a2763a87199b18c)','Life OS/Insurance/documents/woods-walk/08_trisura-TL042547-tenant-liability-evidence-2026-12-12.pdf','Gmail: Patsy also attached "Summary of Coverage - 2026-12-11T180803.pdf" (not filed this run)','Gmail: Steadily cancellation confirmations for SP3-VA-33470384-00 (threads 1a2766fd85586fd1, 1a27714b55e02e07); Steadily case 01848953 opened 12/14 (thread 1a276141585626a0)'])
        p['status']='IN FORCE (per declarations) - Southlake Specialty K0274RE102385-00, 12/12/2026-12/12/2027, $1,268.21 + separate Trisura tenant legal liability $8.50/mo. Prior Steadily SP3-VA-33470384-00 cancelled effective 12/12/2026 at Joshua\'s request - same date the new policy starts at 12:01 a.m., so no gap on the documents. Verified 2026-12-15 (insurance-inbox-watch).'
        oi=p['open_issues']
        oi=[o for o in oi if not o.startswith('STATUS AS OF 2026-11-28/29') and not o.startswith('JM/Southlake REFRESHED QUOTE') and not o.startswith('Private Structures $32,300') and not o.startswith('Personal Property limit is only $3,000') and not o.startswith('Confirm mortgagee/lienholder')]
        oi.insert(0,'RESOLVED 2026-12-15: Southlake/Obie policy bound and issued (K0274RE102385-00, eff 12/12/2026); Steadily SP3-VA-33470384-00 cancelled eff 12/12/2026. Prior Steadily-dec notes (private structures, $3K personal property) no longer apply and were removed.')
        oi.insert(1,'NAMED INSURED: the new dec names Joshua Davis individually, not Farming Infinity Virginia LLC as Joshua asked on 11/28. Fine while title is personal; when the deed moves to the LLC in January, the named insured must be changed (or the LLC added) the same day.')
        oi.insert(2,'Watch for Steadily\'s refund of unearned premium on SP3-VA-33470384-00 (paid by installments on Amex x3001; cancellation confirmation said refund details follow). Steadily case 01848953 still open.')
        oi.insert(3,'Wind/hail losses to the roof settle at Actual Cash Value (roof is 2009); deductible is $5,000 AOP / $7,860 wind-hail (2%), lower than the $10K Joshua asked to quote.')
        oi.insert(4,'Additional Insured endorsement OB DP 02 40 is listed with no name on the dec - confirm who it names.')
        p['open_issues']=oi
        p['last_verified']=T
        p['source']='insurance-inbox-watch run 2026-12-15 (Southlake declarations + Trisura evidence from Patsy Pernia 12/14; Steadily cancellation confirmations 12/14-12/15)'
    if p['id']=='RE-HARDINBERRY-LL':
        p['status']='BOUND - Steadily confirmed in writing 12/14/2026 (Jason Mulkey, case 01822242, threads 1a2767ccbf22efb6 and 1a276eeea57739ff) that SP3-TN-34499700-00 (1/9/2027-1/9/2028) is the ONLY Hardinberry policy going forward. Current OB3-TN-22196824-01 (1/9/2026-1/9/2027) runs to its normal end and is cancelled effective 1/9/2027 (reason: Rewrite); the OB3-TN-22196824-02 renewal is cancelled effective 1/9/2027 (Rewrite), so it never takes effect. Payment: the 12/2 $186.50 attempt FAILED, the 12/4/2026 $186.50 payment POSTED (DCCU x0951) - no duplicate charge. The 12/4 payment-failure risk is resolved. E-signature completion not stated in Steadily\'s reply.'
        oi=p['open_issues']
        oi=[o for o in oi if not o.startswith('URGENT (Joshua only): Steadily payment-failed') and not o.startswith('NEW 2026-12-09 (insurance-inbox-watch)')]
        oi.insert(0,'RESOLVED 2026-12-15: Steadily confirmed 12/14 only SP3-TN-34499700-00 continues; OB3 -01 and -02 both cancelled eff 1/9/2027 (Rewrite); $186.50 posted 12/4 (12/2 attempt failed) - no duplicate. Cancellation confirmations for -01 and -02 attached to thread 1a2767ccbf22efb6.')
        oi.insert(1,'Open: the $80.00 charged 12/9/2026 to Amex x2003 on OB3-TN-22196824-02 (the renewal now cancelled before it starts) was not addressed in Steadily\'s 12/14 reply - watch for a refund or ask Steadily.')
        p['open_issues']=oi
        p['documents'].append('Gmail 12/14/2026 Steadily (Jason Mulkey) replies, case 01822242: threads 1a2767ccbf22efb6 (cancellation_confirmation (3).pdf, (4).pdf) and 1a276eeea57739ff')
        p['last_verified']=T
for r in d['meta'].get('next_renewals_sorted',[]):
    if r.get('id')=='RE-WOODSWALK-LL':
        r['date']='2027-12-12'; r['line']='14300 Woods Walk landlord - Southlake Specialty (via JM/Obie) K0274RE102385-00, term 12/12/2026-12/12/2027, $1,268.21/yr (+ Trisura tenant liability $8.50/mo); Steadily SP3-VA-33470384-00 cancelled 12/12/2026'
    if r.get('id')=='RE-HARDINBERRY-LL':
        r['line']='148 Hardinberry landlord - Steadily SP3-TN-34499700-00 starts 1/9/2027 (only policy going forward, confirmed 12/14/2026); OB3-TN-22196824-01 ends 1/9/2027'
d['meta']['next_renewals_sorted'].sort(key=lambda r: r.get('date') or '9999')
json.dump(d,open(P,'w'),indent=2,ensure_ascii=False)
print('ok')
