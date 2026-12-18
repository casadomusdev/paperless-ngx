# Mail Outcome Webhook

Paperless is the mailer, so only Paperless knows whether an outgoing mail was
actually sent. This webhook publishes that outcome as a small, status-shaped
event, so an external consumer that triggered the mail can react to it instead
of polling the document for the success/failure tag.

It is **not** the content mirror from
[`mail-system.md`](mail-system.md#15-mail-send-webhook-v140)
(`PAPERLESS_MAIL_SEND_WEBHOOK_URL`): that one posts the full body plus base64
attachments before the tags and note are written and carries no status. The
outcome webhook posts no body and no attachments, fires after the tag decision,
and is the success/failure signal.

## Environment Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `PAPERLESS_MAIL_OUTCOME_WEBHOOK_URL` | String | `""` | Target endpoint; empty disables the feature |
| `PAPERLESS_MAIL_OUTCOME_WEBHOOK_TOKEN` | String | `""` | Token/API-key value sent in the auth header |
| `PAPERLESS_MAIL_OUTCOME_WEBHOOK_TOKEN_HEADER` | String | `"Authorization"` | Header name carrying the token |
| `PAPERLESS_MAIL_UID_FIELD_ID` | String | `""` | Custom field (primary key or name) whose value is posted as `mail_uid`; empty omits the key |

## Events

| Event | Fired when |
|-------|-----------|
| `mail_sent` | A workflow mail went out (initial send or a queued retry that finally succeeded) |
| `mail_failed` | The send raised, or the action refused to send: invalid address, no recipients, failed recipient verification |
| `mail_abandoned` | A queued mail gave up — retries exhausted, template error, missing document/action, or invalid recipients on a retry |

`mail_failed` for an initial workflow send is followed by the retry queue, so a
consumer that reacts to it knows the mail is parked and will produce either
`mail_sent` or `mail_abandoned` later.

## Payload

```json
{
  "event": "mail_sent",
  "document_id": 42,
  "mail_uid": "mail-1234",
  "recipients": ["customer@example.com", "cc@example.com"],
  "subject": "Invoice 2025-001",
  "sent_at": "2025-01-15T14:30:00"
}
```

| Field | Always present | Content |
|-------|----------------|---------|
| `event` | yes | `mail_sent`, `mail_failed` or `mail_abandoned` |
| `document_id` | yes | Primary key of the mailed document — the correlation key (`null` for a queued mail whose document is gone) |
| `recipients` | yes | TO + CC + BCC addresses, de-duplicated, in that order |
| `subject` | yes | Rendered subject; for an abandoned queued mail the last rendered subject, or the stored template when the mail never rendered |
| `mail_uid` | only when `PAPERLESS_MAIL_UID_FIELD_ID` is set and the document carries a value | The caller's own mail id from that custom field |
| `sent_at` | on `mail_sent` only | Local `YYYY-MM-DDTHH:MM:SS` — the same stamp the send note carries |
| `error` | on `mail_failed` / `mail_abandoned` | Human-readable reason |
| `attempts` | on `mail_abandoned` only | Attempts used before giving up |

No other keys are sent.

## Delivery

- Fire-and-forget, synchronous in the worker/request: 10 s timeout per attempt,
  one immediate retry, then it gives up.
- A non-2xx answer counts as a failure (retried once).
- A failed delivery is logged at WARNING on the `paperless.mail.outcome` logger
  and reported as `FAILED: ...` — it never changes the mail outcome and never
  raises into the workflow or the queue task.
- With `PAPERLESS_MAIL_SEND_ADD_NOTE=true` the result is appended to the send
  note as its own line:

```
[2025-01-15T14:30:00] Mail to customer@example.com — OK
  Webhook → OK (HTTP 200)
  Outcome webhook → OK (HTTP 200)
```

With the URL unset there is no request, no note line and no log noise.

## Scope

- Only workflow mail actions fire it, plus their retry-queue attempts. Manual
  sends from the document view (`views.email_documents()`) and workflow
  test/preview runs (`use_overrides=True`) do not.
- The event is fired after the tag *decision* but before the workflow loop
  persists it (`document.tags.set(...)`) and before the send note is written.
  The payload is the authoritative outcome — a consumer must not re-read the
  document tags to confirm it.
- The note and the payload share one timestamp, so a consumer can match the
  event to the note line.

## Files Modified

### Backend
- `src/paperless/settings.py` — `MAIL_OUTCOME_WEBHOOK_*` and `MAIL_UID_FIELD_ID`
- `src/documents/mail_outcome.py` — event constants, payload builder,
  `get_mail_uid()`, `fire_mail_outcome_webhook()`
- `src/documents/mail.py` — `create_mail_send_note()` gains `timestamp` and
  `outcome_webhook_note`
- `src/documents/signals/handlers.py` — `email_action()` fires the events after
  the tag decision and passes the result into the note
- `src/documents/email_queue.py` — `mail_sent` on a queued success,
  `mail_abandoned` from `_abandon()`

### Tests
- `src/documents/tests/test_mail_outcome_webhook.py` — disabled feature, payload
  shapes, `mail_uid` lookup by pk and name, token header, non-2xx, timeout
- `src/documents/tests/test_mail_outcome_queue.py` — `mail_abandoned` with
  attempts, queued success posting `mail_sent`

## Version History

- **v1.7.10**: Mail outcome webhook — `mail_sent` / `mail_failed` /
  `mail_abandoned` events with `document_id`, `recipients`, `subject`, optional
  `mail_uid`, `sent_at`, `error` and `attempts`; one retry, 10 s timeout, result
  line in the send note
