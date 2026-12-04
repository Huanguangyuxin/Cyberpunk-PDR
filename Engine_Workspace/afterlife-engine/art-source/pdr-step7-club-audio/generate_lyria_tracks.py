#!/usr/bin/env python3
from __future__ import annotations
"""
Google Gemini API — Lyria 3.5 / Lyria 3 Clip Music Generator & Seamless FLAC Hot-Swapper
(`art-source/pdr-step7-club-audio/generate_lyria_tracks.py`)

Uses the official Gemini Interactions REST API (`POST /v1beta/interactions`,
`Api-Revision: 2026-05-20`) documented in `gemini-api-guides/music-generation.md`.

Security & Project Rules:
  - Reads `GEMINI_API_KEY` ONLY from `os.environ['GEMINI_API_KEY']` (never scans
    other app credentials, never logs or writes secrets to disk).
  - Supports `--dry-run` for offline schema/payload verification without a key.
  - Preserves existing `assets/audio/*.flac.meta.json` GUID sidecars so rebuilding
    (`node scripts/forgeax-native.mjs project build ...`) hot-swaps the generated
    Google Lyria tracks into the club with zero TypeScript changes.

Usage:
  # 1. Offline dry-run verification (no API key needed):
  /Applications/Blender.app/Contents/Resources/*/python/bin/python3* \\
    art-source/pdr-step7-club-audio/generate_lyria_tracks.py --dry-run

  # 2. Live Google Lyria generation + automatic seamless FLAC mastering:
  GEMINI_API_KEY="your_ai_studio_key" \\
    /usr/bin/python3 art-source/pdr-step7-club-audio/generate_lyria_tracks.py --model lyria-3-clip-preview
"""
import argparse
import base64
import datetime
import hashlib
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
import wave

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
OUT_AUDIO_DIR = os.path.join(ROOT, 'assets/audio')
STAGE_DIR = os.path.join(ROOT, '.assetlib/staging/lyria')
ENDPOINT = 'https://generativelanguage.googleapis.com/v1beta/interactions'
API_REVISION = '2026-05-20'

TRACK_SPECS = [
    {
        'key': 'stage_black_sapphire',
        'target_flac': 'stage_black_sapphire_main.flac',
        'prompt': (
            'Instrumental futuristic luxury cyberpunk club track inspired by high-society '
            'penthouse synth-pop and dark electronic dance music, 138 BPM in A minor. '
            'Deep pulsing sub-bass, sleek electronic four-on-the-floor drums, shimmering '
            'glassy arpeggiated synthesizers, hypnotic ethereal synth leads, glamorous '
            'melancholic cyberpunk atmosphere, clean studio master suitable for seamless looping.'
        ),
    },
    {
        'key': 'suite_vip_lounge',
        'target_flac': 'suite_vip_lounge_loop.flac',
        'prompt': (
            'Instrumental cyber-noir private VIP lounge music played through a warm vacuum-tube '
            'Hi-Fi amplifier, 92 BPM in F minor. Silky Fender Rhodes electric piano chords, '
            'warm upright & analog sub-bass, subtle brushed downtempo lo-fi percussion, '
            'intimate late-night futuristic neo-jazz atmosphere for quiet conversation.'
        ),
    },
    {
        'key': 'vip_2f_velvet_pad',
        'target_flac': 'vip_2f_velvet_pad_loop.flac',
        'prompt': (
            'Instrumental warm cyberpunk velvet ambient synth pad soundscape, 96 BPM in A minor. '
            'Lush slow-evolving analog poly-synth chords, gentle crystalline harmonic shimmer, '
            'no heavy drums, calm floating upper-balcony lounge atmosphere.'
        ),
    },
]


def build_payload(model: str, prompt_text: str, image_path: str | None = None) -> dict:
    if image_path and os.path.exists(image_path):
        ext = os.path.splitext(image_path)[1].lower()
        mime = 'image/png' if ext == '.png' else 'image/jpeg'
        b64 = base64.b64encode(open(image_path, 'rb').read()).decode('ascii')
        return {
            'model': model,
            'input': [
                {'type': 'text', 'text': prompt_text},
                {'type': 'image', 'mime_type': mime, 'data': b64},
            ],
        }
    return {'model': model, 'input': prompt_text}


def extract_audio_b64(resp_obj: dict) -> str | None:
    if isinstance(resp_obj.get('output_audio'), dict) and resp_obj['output_audio'].get('data'):
        return resp_obj['output_audio']['data']
    for step in resp_obj.get('steps', []):
        if step.get('type') == 'model_output':
            for item in step.get('content', []):
                if item.get('type') == 'audio' and item.get('data'):
                    return item['data']
    return None


def crossfade_mp3_to_flac(mp3_path: str, out_flac_path: str, xfade_sec: float = 2.0) -> dict:
    """Convert generated 44.1kHz stereo MP3 -> seamless equal-power looped lossless FLAC."""
    os.makedirs(STAGE_DIR, exist_ok=True)
    tmp_wav = os.path.join(STAGE_DIR, '_lyria_decoded.wav')
    out_wav = os.path.join(STAGE_DIR, '_lyria_looped.wav')
    subprocess.run(['afconvert', '-f', 'WAVE', '-d', 'LEI16@44100', mp3_path, tmp_wav], check=True)

    # Use pure standard-library `wave` + `array` + `math` so `/usr/bin/python3` works without numpy!
    import array
    import math

    with wave.open(tmp_wav, 'rb') as wf:
        ch = wf.getnchannels()
        sr = wf.getframerate()
        nf = wf.getnframes()
        samples = array.array('h')
        samples.frombytes(wf.readframes(nf))

    # Strip 45ms MP3 encoder delay at head/tail
    trim_frames = int(0.045 * sr)
    usable_frames = nf - 2 * trim_frames
    xf_frames = min(int(xfade_sec * sr), usable_frames // 4)
    body_frames = usable_frames - xf_frames

    start_idx = trim_frames * ch
    tail_idx = (trim_frames + body_frames) * ch
    out_samples = array.array('h', samples[start_idx:start_idx + body_frames * ch])

    for f in range(xf_frames):
        t = f / float(xf_frames)
        fi = math.sin(0.5 * math.pi * t)
        fo = math.cos(0.5 * math.pi * t)
        for c in range(ch):
            v = out_samples[f * ch + c] * fi + samples[tail_idx + f * ch + c] * fo
            out_samples[f * ch + c] = max(-32767, min(32767, int(round(v))))

    with wave.open(out_wav, 'wb') as wf:
        wf.setnchannels(ch)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(out_samples.tobytes())

    subprocess.run(['afconvert', '-f', 'flac', '-d', 'flac', out_wav, out_flac_path], check=True)
    sha = hashlib.sha256(open(out_flac_path, 'rb').read()).hexdigest()
    return {
        'flac': out_flac_path,
        'durationSec': round(body_frames / float(sr), 3),
        'bytes': os.path.getsize(out_flac_path),
        'sha256': sha,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description='Generate Black Sapphire & VIP Suite tracks with Google Lyria.')
    parser.add_argument('--model', default='lyria-3-clip-preview', choices=['lyria-3-clip-preview', 'lyria-3.5'])
    parser.add_argument('--only', default='all', choices=['all', 'stage_black_sapphire', 'suite_vip_lounge', 'vip_2f_velvet_pad'])
    parser.add_argument('--image', default=None, help='Optional scene screenshot PNG/JPG for multimodal conditioning')
    parser.add_argument('--dry-run', action='store_true', help='Validate REST request payloads offline without calling API')
    args = parser.parse_args()

    selected = [s for s in TRACK_SPECS if args.only == 'all' or s['key'] == args.only]

    if args.dry_run:
        preview = []
        for spec in selected:
            payload = build_payload(args.model, spec['prompt'], args.image)
            if isinstance(payload.get('input'), list):
                payload = {
                    **payload,
                    'input': [
                        blk if blk['type'] != 'image' else {**blk, 'data': f"<redacted base64 ({len(blk['data'])} chars)>"}
                        for blk in payload['input']
                    ],
                }
            preview.append({
                'endpoint': ENDPOINT,
                'headers': {
                    'Content-Type': 'application/json',
                    'Api-Revision': API_REVISION,
                    'x-goog-api-key': '<from env GEMINI_API_KEY>',
                },
                'targetAsset': f"assets/audio/{spec['target_flac']}",
                'payload': payload,
            })
        print(json.dumps({'dryRun': True, 'tracks': preview}, indent=2))
        return 0

    api_key = os.environ.get('GEMINI_API_KEY', '').strip()
    if not api_key:
        sys.stderr.write(
            'ERROR: GEMINI_API_KEY is not set in environment.\n'
            'Run with: GEMINI_API_KEY="your_key" /usr/bin/python3 '
            'art-source/pdr-step7-club-audio/generate_lyria_tracks.py\n'
        )
        return 3

    os.makedirs(STAGE_DIR, exist_ok=True)
    receipts = []
    for spec in selected:
        payload = build_payload(args.model, spec['prompt'], args.image)
        req = urllib.request.Request(
            ENDPOINT,
            data=json.dumps(payload).encode('utf-8'),
            headers={
                'Content-Type': 'application/json',
                'Api-Revision': API_REVISION,
                'x-goog-api-key': api_key,
            },
            method='POST',
        )
        print(f"[Lyria] Generating {spec['key']} with model={args.model} ...")
        try:
            with urllib.request.urlopen(req, timeout=240) as resp:
                resp_json = json.loads(resp.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            err_body = e.read().decode('utf-8', 'ignore')[:500]
            sys.stderr.write(f"[Lyria] HTTP {e.code} on {spec['key']}: {err_body}\n")
            return 1

        audio_b64 = extract_audio_b64(resp_json)
        if not audio_b64:
            sys.stderr.write(f"[Lyria] No audio block returned for {spec['key']} (id={resp_json.get('id')})\n")
            return 1

        raw_mp3 = os.path.join(STAGE_DIR, f"{spec['key']}_raw.mp3")
        with open(raw_mp3, 'wb') as f:
            f.write(base64.b64decode(audio_b64))

        target_flac = os.path.join(OUT_AUDIO_DIR, spec['target_flac'])
        master_info = crossfade_mp3_to_flac(raw_mp3, target_flac)
        receipts.append({
            'timestamp': datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'key': spec['key'],
            'requestedModel': args.model,
            'interactionId': resp_json.get('id', 'unknown'),
            'status': resp_json.get('status', 'completed'),
            **master_info,
        })
        print(f"[Lyria] Mastered {spec['target_flac']} ({master_info['durationSec']}s, {master_info['bytes']//1024} KB)")

    receipt_path = os.path.join(os.path.dirname(__file__), 'lyria_generation_receipt.json')
    with open(receipt_path, 'w', encoding='utf-8') as f:
        json.dump({'generator': 'Google Gemini Interactions API (Lyria)', 'tracks': receipts}, f, indent=2)
    print(f'[Lyria] Saved generation receipt to {receipt_path}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
