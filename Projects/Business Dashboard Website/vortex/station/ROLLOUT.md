# Vortex Station rollout (store PCs)

Decision (Joshua, 12/3): nothing goes to store PCs until the Vortex design and content review is final.
Full launch Jan 1, 2027, so staff aren't distracted during the holidays. Pilot on Culpeper3 first.

## Before the pilot
1. Joshua's review comments are built and approved.
2. Tile list is final (gateway.js APPS).
3. In Intune, find the store-PC group and the Windows store login on Culpeper3. Put that login in the kiosk XML <Config> in place of "Users", so vpadmin stays unlocked.
4. Through Action1 or Intune inventory, confirm where Bravo is installed on Culpeper3. Make sure launch.ps1 finds it.

## Pilot (Culpeper3, after store close, a few days before Jan 1)
1. Intune platform script: Install-VortexStation.ps1, assigned to Culpeper3 only.
2. Intune custom profile: OMA-URI ./Vendor/MSFT/AssignedAccess/Configuration, value = VortexStation-AssignedAccess.xml, assigned to Culpeper3 only.
3. Check: Windows sign-in opens Vortex; the Bravo tile opens Bravo; other sites are blocked; vpadmin is unaffected.
4. Undo if needed: remove both assignments, then run Remove-Item HKLM:\SOFTWARE\Policies\Microsoft\Edge\URLBlocklist.

## Launch (Jan 1)
Assign both to the other 9 Intune PCs. Lexington waits until its PCs are replaced and on Intune.
