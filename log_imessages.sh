#!/usr/bin/env bash
set -euo pipefail

DB_PATH="${IMESSAGE_DB:-$HOME/Library/Messages/chat.db}"
LOG_DIR="${IMESSAGE_LOG_DIR:-$HOME/Desktop/iMessageLogs}"
TODAY="$(date +"%Y-%m-%d")"
LOG_FILE="$LOG_DIR/$TODAY.md"
TEMP_DIR="$(mktemp -d)"
TEMP_DB="$TEMP_DIR/chat.db"

cleanup() {
  rm -rf "$TEMP_DIR"
}
trap cleanup EXIT

if [[ ! -f "$DB_PATH" ]]; then
  echo "Could not find Messages database at: $DB_PATH" >&2
  exit 1
fi

if [[ ! -r "$DB_PATH" ]]; then
  cat >&2 <<EOF
Cannot read the Messages database.

On macOS, grant Full Disk Access to the terminal app running this script,
then try again.
EOF
  exit 1
fi

mkdir -p "$LOG_DIR"

# Copy the database and sidecar files first so sqlite reads a stable snapshot.
rsync -a "$DB_PATH"* "$TEMP_DIR/"

{
  printf '# iMessage Export - %s\n\n' "$TODAY"
  sqlite3 "$TEMP_DB" <<'SQL' | awk -F '\t' '
    {
      time = $1
      sender = ($2 == "" ? "Unknown" : $2)
      text = ($3 == "" ? "[No text body]" : $3)
      printf "- **%s (%s)**: %s\n", time, sender, text
    }
  '
.mode tabs
SELECT datetime(message.date / 1000000000 + 978307200, 'unixepoch', 'localtime'),
       COALESCE(handle.id, 'Me'),
       COALESCE(message.text, '')
FROM message
LEFT JOIN handle ON message.handle_id = handle.ROWID
WHERE message.date / 1000000000 + 978307200 >=
      CAST(strftime('%s', 'now', 'localtime', 'start of day', 'utc') AS INTEGER)
ORDER BY message.date ASC;
SQL
} > "$LOG_FILE"

echo "Saved iMessage logs to $LOG_FILE"
