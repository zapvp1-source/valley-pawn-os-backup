#!/bin/bash
# Read-only LAN survey from the Mac host (added 2026-12-19, customer-account-answers item).
# Finds the old Mac Studio on the home LAN: ping sweep, ARP table, Bonjour names, open ports.
# Changes nothing on any machine.
SUB="${1:-10.0.0}"
echo "== this host =="; scutil --get ComputerName; scutil --get LocalHostName; ipconfig getifaddr en0; ipconfig getifaddr en1
echo "== ping sweep $SUB.1-254 =="
for i in $(seq 1 254); do ping -c1 -W 300 "$SUB.$i" >/dev/null 2>&1 & done; wait
echo "== arp table =="; arp -an | grep -v incomplete
echo "== bonjour ssh / screen-sharing / smb / device-info (8s each) =="
for t in _ssh._tcp _rfb._tcp _smb._tcp _device-info._tcp _companion-link._tcp; do
  echo "-- $t"; ( dns-sd -B "$t" local. & P=$!; sleep 8; kill $P ) 2>/dev/null | grep -i add
done
echo "== reverse names + ports for each live host =="
for ip in $(arp -an | grep -v incomplete | sed -n 's/.*(\(10\.[0-9.]*\)).*/\1/p' | sort -u); do
  n=""; r=""   # 2026-12-19: smbutil/dig lookups hung the host queue; ports only
  ports=""; for p in 22 445 548 5900 88; do nc -z -G1 "$ip" $p 2>/dev/null && ports="$ports $p"; done
  echo "$ip | open:$ports"
done
echo "== ssh banner 10.0.0.236 =="; nc -G2 10.0.0.236 22 </dev/null 2>/dev/null | head -1
exit 0
