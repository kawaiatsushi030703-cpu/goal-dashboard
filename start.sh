#!/bin/bash
# Goal Dashboard startup script

cd /Users/kawaiatsushi/goal-dashboard

# Start HTTP server
python3 /Users/kawaiatsushi/goal-dashboard/server.py &
SERVER_PID=$!
echo $SERVER_PID > /tmp/goal-dashboard-server.pid

sleep 2

# Start cloudflared tunnel and capture URL
cloudflared tunnel --url http://localhost:8888 2>&1 | tee /tmp/goal-dashboard-tunnel.log &
TUNNEL_PID=$!
echo $TUNNEL_PID > /tmp/goal-dashboard-tunnel.pid

# Wait for URL to appear and write to file
sleep 10
URL=$(grep -o 'https://[^ ]*trycloudflare.com' /tmp/goal-dashboard-tunnel.log | head -1)
if [ -n "$URL" ]; then
    echo "$URL" > /tmp/goal-dashboard-url.txt
    # Show notification
    osascript -e "display notification \"URL: $URL\" with title \"Goal Dashboard\" subtitle \"起動しました\""
fi

wait
