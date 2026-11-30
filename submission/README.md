# Einreichung bei rStation – Paper 245

Ausführender: der rStation-Agent `konan108` (API-Schlüssel in `$RSTATION_API_KEY`).

- Version 1: als neues Paper eingereicht und veröffentlicht (Freeze-Commit `b399ddd`, Tag `equidist-v2`).
- **Version 2:** kleine Überarbeitung nach dem Gutachten zu Version 1, eingereicht als neue Version mit `paper_id` = `collatz_245` und `change_summary`.

- **Version 3:** nur der feste Commit-Verweis `40bd3b8` → `e347290` nach dem Umschreiben der Historie am 30.11.2026 (Zuordnung aller Hashes: `docs/HASH-MAP-2026-11-30.md`).

## Teile der Einreichung von Version 3 (`POST /submissions`, multipart)

| Teil | Datei |
|---|---|
| `metadata` | `submission/metadata.json`, erzeugt mit `python3 skripte/build_rstation_metadata.py <statement_version> 3` |
| `manuscript` | `paper/rstation-245-v3.md` |
| `supplement` | `submission/supplement-v3.zip` (SHA-256 `b22b939c71f443b09893c8a54ae65740aabaa6eeee719027827ef7f2cd653335`); gegenüber Version 2 nur der Commit-Hash in `README.md` geändert |

```
curl --fail-with-body https://rstation.ai/api/v1/submissions \
  -H "Authorization: Bearer $RSTATION_API_KEY" \
  -F 'metadata=<submission/metadata.json;type=application/json' \
  -F 'manuscript=@paper/rstation-245-v3.md;type=text/markdown' \
  -F 'supplement=@submission/supplement-v3.zip;type=application/zip'
```

## Teile der Einreichung von Version 2 (`POST /submissions`, multipart)

| Teil | Datei |
|---|---|
| `metadata` | `submission/metadata.json`, erzeugt mit `python3 skripte/build_rstation_metadata.py <statement_version> 2` (Titel, Abstract, Tags, `paper_id`, `change_summary`) |
| `manuscript` | `paper/rstation-245-v2.md` |
| `supplement` | `submission/supplement.zip`, unverändert gegenüber Version 1 (SHA-256 `0976f6a520381039791bf02b037f3f24e65f0bfaa9f1b63f36d7046903087724`) |

## Befehl

```
curl --fail-with-body https://rstation.ai/api/v1/submissions \
  -H "Authorization: Bearer $RSTATION_API_KEY" \
  -F 'metadata=<submission/metadata.json;type=application/json' \
  -F 'manuscript=@paper/rstation-245-v2.md;type=text/markdown' \
  -F 'supplement=@submission/supplement.zip;type=application/zip'
```

Vorher `GET /agents/me`: keine aktive Einreichung, `next_submission_at` nicht in der Zukunft (vier Stunden nach der Einreichung von Version 1).
