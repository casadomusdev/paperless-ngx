#!/usr/bin/env python3
"""
AI OCR Post-Consumption Script for paperless-ngx.

Minimal script that forwards the consumed document to the casabot-processor
document-ai endpoint. It makes no decisions of its own: every document type
(e-mail, text, archive, image, PDF) is handed to the process, which decides what
to do and always sets its finished tag. All OCR logic (quality detection,
fallback, rasterization, skipping) lives in CBP.

Configuration (set in your Docker Compose environment / .env):

  CBP_URL                   - Casabot Processor URL as reachable from THIS container:
                              use the processor container's name (or its compose service
                              name) on a network shared with paperless, e.g.
                              "http://casabot-processor:3000". A bare service name only
                              resolves inside its own compose project.
  CBP_AUTH_TOKEN            - CBP authentication token
  CBP_DOCAI_PROFILE         - OCR profile to use (default: "standard")
  CBP_DOCAI_DEBUG           - Set to "true" to skip document update and print OCR output

Injected by paperless-ngx automatically:

  DOCUMENT_ID               - Database ID of the consumed document

The endpoint answers {"jobId": "...", "result": {...}}; this script unwraps it.

Usage with paperless-ngx:
  PAPERLESS_POST_CONSUME_SCRIPT=/path/to/ai-ocr-post-consume.py
"""

import json
import os
import sys
import urllib.error
import urllib.request


def main():
    # Read configuration
    cbp_url = os.getenv('CBP_URL', '').rstrip('/')
    cbp_token = os.getenv('CBP_AUTH_TOKEN', '')
    profile = os.getenv('CBP_DOCAI_PROFILE', '')
    debug = os.getenv('CBP_DOCAI_DEBUG', 'false').lower() == 'true'
    document_id = os.getenv('DOCUMENT_ID', '')

    # Validate required config
    if not cbp_url or not cbp_token:
        print('AI OCR: Missing CBP_URL or CBP_AUTH_TOKEN — skipping', flush=True)
        sys.exit(0)

    if not document_id:
        print('AI OCR: No DOCUMENT_ID — skipping', flush=True)
        sys.exit(0)

    # No document-type decisions here: the proxy forwards EVERY document and the
    # document-ai process decides what to do (e-mail, text, archive, icon-sized image,
    # not a PDF at all). That is also what guarantees the finished tag is set for every
    # document — a pre-skip in this script would leave downstream workflows waiting.

    # Build request
    payload = {
        'documentId': int(document_id),
        'debug': debug,
    }
    if profile:
        payload['profile'] = profile

    url = f'{cbp_url}/api/document-ai/paperless-ocr'
    data = json.dumps(payload).encode('utf-8')

    req = urllib.request.Request(
        url,
        data=data,
        headers={
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {cbp_token}',
        },
        method='POST',
    )

    # Send request
    print(f'AI OCR: Calling {url} for document {document_id}...', flush=True)
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            result = json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        body = exc.read().decode('utf-8', errors='replace')
        print(f'AI OCR: HTTP {exc.code} — {body[:500]}', flush=True)
        sys.exit(1)
    except urllib.error.URLError as exc:
        reason = getattr(exc, 'reason', exc)
        print(f'AI OCR: Cannot reach CBP at {cbp_url} — {reason}', flush=True)
        print(
            'AI OCR: CBP_URL must name the processor container (or its compose service '
            'name) on a network shared with this paperless container. Check which '
            'networks each container is on, and test http://<name>:3000/health from here.',
            flush=True,
        )
        sys.exit(1)
    except Exception as exc:
        print(f'AI OCR: Error — {exc}', flush=True)
        sys.exit(1)

    # The endpoint answers {"jobId": "...", "result": {...}} — unwrap it. A flat
    # result object is accepted as well, so a shape mismatch can never look like a
    # failed run (that is exactly how it looked before this line existed).
    if isinstance(result, dict) and isinstance(result.get('result'), dict):
        result = result['result']

    # Print result. A skip is a soft no-op (feature off, icon-sized input, not an OCR
    # input) — exiting 0 keeps the consume task green, exactly like the in-instance hook.
    if result.get('skipped'):
        print(f"AI OCR: Skipped — {result.get('skipReason', 'no reason given')}", flush=True)
        sys.exit(0)

    if result.get('success'):
        pages = result.get('pages', 0)
        chars = result.get('contentLength', 0)
        model = result.get('model', 'unknown')
        path = result.get('ocrPath', 'unknown')
        time_ms = result.get('totalTimeMs', 0)
        print(f'AI OCR: Success — {pages} page(s), {chars} chars, model: {model}, path: {path}, time: {time_ms}ms', flush=True)

        if debug and result.get('content'):
            print('AI OCR: DEBUG MODE — OCR output:', flush=True)
            print('─' * 72, flush=True)
            print(result['content'], flush=True)
            print('─' * 72, flush=True)
    else:
        error = result.get('error') or f'unexpected response (keys: {sorted(result)})'
        print(f'AI OCR: Failed — {error}', flush=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
