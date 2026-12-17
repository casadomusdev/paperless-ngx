#!/usr/bin/env python3
"""
AI OCR Post-Consumption Script for paperless-ngx.

Minimal script that calls the casabot-processor document-ai API endpoint.
All OCR logic (quality detection, fallback, rasterization) lives in CBP.

Configuration (set in your Docker Compose environment / .env):

  CBP_URL                   - Casabot Processor URL, e.g. "http://processor:3000"
  CBP_AUTH_TOKEN            - CBP authentication token
  CBP_DOCAI_PROFILE         - OCR profile to use (default: "standard")
  CBP_DOCAI_DEBUG           - Set to "true" to skip document update and print OCR output

Injected by paperless-ngx automatically:

  DOCUMENT_ID               - Database ID of the consumed document
  DOCUMENT_MIME_TYPE        - MIME type of the document (e.g. "application/pdf")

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
    doc_mime = os.getenv('DOCUMENT_MIME_TYPE', '').lower().strip()

    # Validate required config
    if not cbp_url or not cbp_token:
        print('AI OCR: Missing CBP_URL or CBP_AUTH_TOKEN — skipping', flush=True)
        sys.exit(0)

    if not document_id:
        print('AI OCR: No DOCUMENT_ID — skipping', flush=True)
        sys.exit(0)

    # Skip documents that cannot be OCR'd (e-mails, plain text, archives, audio/video).
    # Exiting 0 keeps paperless-ngx from failing the whole consume task; CBP skips the same
    # documents from their bytes, so this is only the cheap early exit.
    if doc_mime.startswith(('message/', 'text/', 'audio/', 'video/')) or doc_mime in (
        'application/zip',
        'application/x-7z-compressed',
        'application/x-rar-compressed',
        'application/gzip',
    ):
        print(f'AI OCR: Skipping non-OCR document (MIME type: {doc_mime})', flush=True)
        sys.exit(0)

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
        print(f'AI OCR: Connection error — {exc.reason}', flush=True)
        sys.exit(1)
    except Exception as exc:
        print(f'AI OCR: Error — {exc}', flush=True)
        sys.exit(1)

    # Print result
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
        error = result.get('error', 'Unknown error')
        print(f'AI OCR: Failed — {error}', flush=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
