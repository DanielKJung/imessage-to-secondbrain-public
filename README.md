# iMessage to Second Brain

Small local scripts for exporting the current day's macOS Messages data into a Markdown log that can be moved into a notes system.

The scripts run entirely on your Mac. They do not upload data or call any external service.

## Requirements

- macOS with Messages enabled
- `bash`, `sqlite3`, and `rsync`
- Python 3 for `decode_attributed.py`
- Full Disk Access for the terminal app that runs these scripts

## Usage

Export today's message text to `~/Desktop/iMessageLogs/YYYY-MM-DD.md`:

```bash
./log_imessages.sh
```

Use a custom output folder:

```bash
IMESSAGE_LOG_DIR="$HOME/Documents/iMessageLogs" ./log_imessages.sh
```

Use a copied Messages database instead of the default location:

```bash
IMESSAGE_DB="/path/to/chat.db" ./log_imessages.sh
```

Decode `attributedBody` rows from a copied database:

```bash
python3 decode_attributed.py /path/to/chat.db --today
```

## Privacy Notes

`~/Library/Messages/chat.db` contains private conversations, phone numbers, email addresses, attachments metadata, and other personal data. Do not commit database copies, generated logs, contact exports, screenshots, or local debugging files.

This repository intentionally ignores common local exports and database snapshots.

## Limitations

- `log_imessages.sh` exports `message.text`; some rich messages, reactions, attachments, or edited content may not appear as plain text.
- `decode_attributed.py` is a helper for inspecting copied databases and may not decode every Apple archived object shape.
- macOS privacy permissions can block database reads until Full Disk Access is granted.
