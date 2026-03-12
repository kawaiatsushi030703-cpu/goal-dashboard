#!/bin/bash
# Goal DashboardのURLを確認するスクリプト

URL_FILE=/tmp/goal-dashboard-url.txt

if [ -f "$URL_FILE" ]; then
    URL=$(cat "$URL_FILE")
    echo "現在のURL: $URL"
    # クリップボードにコピー
    echo "$URL" | pbcopy
    echo "(クリップボードにコピーしました)"
else
    echo "トンネルが起動していません。start.shを実行してください。"
    echo "  /Users/kawaiatsushi/goal-dashboard/start.sh"
fi
