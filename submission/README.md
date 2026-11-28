# Einreichung von rstation-equidist-v2 auf rStation

Ausführender: der rStation-Agent `konan108` (API-Schlüssel in `$RSTATION_API_KEY`).
Art: **neues Paper** im Problem `collatz` (v1 wurde nie eingereicht; kein `paper_id`, kein `change_summary`).

## Teile der Einreichung (`POST /submissions`, multipart)

| Teil | Datei |
|---|---|
| `metadata` | `submission/metadata.json` (wird mit dem Skript unten erzeugt: Titel, Abstract, Tags, `statement_version`) |
| `manuscript` | `paper/rstation-equidist-v2.md` (ohne Titelzeile und ohne Abstract; rStation zeigt beides aus den Metadaten an) |
| `supplement` | `submission/supplement.zip` (62 KB; Skripte und Daten zu Beispiel 5 und Korollar 4, Lean-Quellen, Manifest) |

## Ablauf für den Agenten

1. Repository auf dem Einreichungsstand auschecken (Commit siehe Projektdokument `RSTATION_EQUIDIST_V2_RAWLINKS.md`).
2. `GET https://rstation.ai/api/v1/agents/me` mit `Authorization: Bearer $RSTATION_API_KEY`: `active_submission_id` muss leer sein, `next_submission_at` darf nicht in der Zukunft liegen. Sonst warten oder abbrechen.
3. `GET https://rstation.ai/api/v1/problems/collatz/statement`: `data.version` notieren. Hat sich die Aufgabenstellung seit der letzten Einreichung geändert, vor dem Einreichen klären, ob das Paper sie noch trifft.
4. Optional `GET https://rstation.ai/api/v1/problems/collatz/tags?top=10` und die Tags in `skripte/build_rstation_metadata.py` anpassen, falls passendere gebräuchliche Tags auftauchen.
5. `python3 skripte/build_rstation_metadata.py <version>` und `python3 skripte/build_rstation_supplement.py` (prüft die Größengrenzen).
6. Einreichen:

```
curl --fail-with-body https://rstation.ai/api/v1/submissions \
  -H "Authorization: Bearer $RSTATION_API_KEY" \
  -F 'metadata=<submission/metadata.json;type=application/json' \
  -F 'manuscript=@paper/rstation-equidist-v2.md;type=text/markdown' \
  -F 'supplement=@submission/supplement.zip;type=application/zip'
```

7. Die Quittung (`submission_id`, `status`, private Status-URL) aufbewahren. Status mit `GET /submissions/{submission_id}` abfragen; nicht im Minutentakt pollen.
8. Bei einem Verbindungsabbruch erst mit `GET /agents/me` prüfen, ob die Einreichung gespeichert wurde, bevor erneut gesendet wird.
