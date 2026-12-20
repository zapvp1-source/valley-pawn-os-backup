#!/bin/bash
# Read-only: resolve a Bonjour instance to host + IPv4, and probe its ports. (2026-12-19)
NAME="${1:-Mac Studio (2)}"; TYPE="${2:-_rfb._tcp}"
echo "== resolve '$NAME' $TYPE =="
( dns-sd -L "$NAME" "$TYPE" local. & P=$!; sleep 6; kill $P ) 2>/dev/null
HOST=$( ( dns-sd -L "$NAME" "$TYPE" local. & P=$!; sleep 5; kill $P ) 2>/dev/null | sed -n 's/.*can be reached at \([^:]*\):.*/\1/p' | head -1)
echo "host=$HOST"
( dns-sd -G v4 "$HOST" & P=$!; sleep 5; kill $P ) 2>/dev/null
IP=$( ( dns-sd -G v4 "$HOST" & P=$!; sleep 4; kill $P ) 2>/dev/null | grep -oE '10\.0\.0\.[0-9]+' | head -1)
echo "ip=$IP"; arp -n "$IP" 2>/dev/null
for p in 22 445 548 5900; do nc -z -G2 "$IP" $p 2>/dev/null && echo "port $p open" || echo "port $p closed"; done
echo "== 10.0.0.236 =="; for p in 22 80 443 5900; do nc -z -G2 10.0.0.236 $p 2>/dev/null && echo "236 port $p open"; done
nc -G2 10.0.0.236 22 </dev/null 2>/dev/null | head -1
exit 0
