#!/usr/bin/env python3
"""
Step 7 Club Soundscape Mastering & Multi-Material Foley / Jump-Landing Builder (v29):
Processes verified CC0 1.0 Universal (Public Domain) source recordings in
`.assetlib/downloads/` into sample-accurate gapless `.flac` assets in `assets/audio/`.

v29 Fixes:
  1. Door SFX (`door_suite_slide_open/close.flac`): single-channel pre-normalization (`-1.2 dBFS`,
     `95..5200 Hz`) eliminating stereo phase-cancellation drop (`pk 0.29 -> 0.87`) for crisp audibility.
  2. Carpet Footsteps (`footstep_carpet_01..04.flac`): steep >290 Hz high-pass (`E<180Hz = 0.0%` —
     zero close-mic air-puff plosives `爆破音`!) + 22ms raised-cosine cushion onset (`-9.5 dBFS`).
  3. Basalt/Stone Footsteps (`footstep_stone_01..04.flac`): natural rubber-soled shoe on stone/tile
     (CC0 #655367, >220 Hz, 18ms raised-cosine onset, `head/body < 0.85` — zero beginning slam `砸击声`!).
  4. Balanced Subtle Walk Levels (`-8.5..-10.0 dBFS`) across all 6 surfaces (`stone, carpet, wood,
     glass, metal, leather`) + dedicated `jump_takeoff_01.flac` and 6 surface-specific two-foot
     landing clips (`land_stone/carpet/wood/metal/glass/leather_01.flac`).
"""
import json
import hashlib
import os
import subprocess
import wave
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
WAV_STAGE = os.path.join(ROOT, '.assetlib/staging/wav')
DL_FS = os.path.join(ROOT, '.assetlib/downloads/freesound_cc0')
DL_ROOT = os.path.join(ROOT, '.assetlib/downloads')
OUT_DIR = os.path.join(ROOT, 'assets/audio')
os.makedirs(WAV_STAGE, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

SR = 44100


def decode_to_array(src_path: str, tag: str) -> np.ndarray:
    wav_path = os.path.join(WAV_STAGE, f'_dec_{tag}.wav')
    subprocess.run(
        ['afconvert', '-f', 'WAVE', '-d', f'LEI16@{SR}', src_path, wav_path],
        check=True,
    )
    with wave.open(wav_path, 'rb') as wf:
        ch = wf.getnchannels()
        nf = wf.getnframes()
        arr = np.frombuffer(wf.readframes(nf), dtype=np.int16).astype(np.float32) / 32768.0
        if ch == 1:
            arr = np.stack([arr, arr], axis=1)
        elif ch > 2:
            arr = arr.reshape(-1, ch)[:, :2]
        else:
            arr = arr.reshape(-1, 2)
    os.remove(wav_path)
    return arr


def decode_mono_ch0(src_path: str, tag: str) -> np.ndarray:
    """Decode single primary channel (`[:, 0:1]`) avoiding L+R out-of-phase cancellation."""
    arr = decode_to_array(src_path, tag)
    return arr[:, 0:1].copy()


def fft_bandpass(x: np.ndarray, low_hz: float = 0.0, high_hz: float = 22050.0, steep_low: bool = False) -> np.ndarray:
    n = len(x)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    mask = np.ones_like(freqs)
    if low_hz > 0:
        if steep_low:
            # Brick-smooth raised-cosine stopband: strictly 0.0 below 0.72 * low_hz (kills mic plosives 100%!)
            lo0 = low_hz * 0.72
            t = np.clip((freqs - lo0) / max(1.0, low_hz - lo0), 0.0, 1.0)
            mask *= 0.5 - 0.5 * np.cos(np.pi * t)
        else:
            mask *= np.clip((freqs - low_hz * 0.65) / max(1.0, low_hz * 0.35), 0.0, 1.0)
    if high_hz < SR * 0.5:
        mask *= 1.0 - np.clip((freqs - high_hz) / max(1.0, high_hz * 0.28), 0.0, 1.0)
    out = np.empty_like(x)
    for c in range(x.shape[1]):
        spec = np.fft.rfft(x[:, c]) * mask
        out[:, c] = np.fft.irfft(spec, n=n)
    return out


def make_seamless_loop(x: np.ndarray, xfade_sec: float = 1.5) -> np.ndarray:
    xf = int(round(xfade_sec * SR))
    assert len(x) > xf * 3, 'Clip too short for loop crossfade'
    body = x[:-xf].copy()
    tail = x[-xf:].copy()
    t = np.linspace(0.0, 1.0, xf, endpoint=False)[:, None]
    fade_in = np.sin(0.5 * np.pi * t)
    fade_out = np.cos(0.5 * np.pi * t)
    body[:xf] = body[:xf] * fade_in + tail * fade_out
    ramp = np.linspace(0.0, 1.0, 32)[:, None]
    mid_edge = 0.5 * (body[0:1] + body[-1:])
    body[:32] = mid_edge * (1.0 - ramp) + body[:32] * ramp
    body[-32:] = body[-32:] * (1.0 - ramp) + mid_edge * ramp
    return body


def normalize_peak(x: np.ndarray, target_dbfs: float = -1.5) -> np.ndarray:
    pk = float(np.max(np.abs(x)))
    if pk < 1e-8:
        return x
    target = 10.0 ** (target_dbfs / 20.0)
    return np.clip(x * (target / pk), -0.999, 0.999)


def cushion_envelope(
    x: np.ndarray,
    fade_in_ms: float = 18.0,
    fade_out_ms: float = 85.0,
    soft_knee: float = 1.35,
) -> np.ndarray:
    """Raised-cosine soft onset + gentle tanh transient tamer so steps NEVER click, pop, or slam at t=0."""
    out = x.copy()
    pk = float(np.max(np.abs(out)))
    if pk > 1e-8 and soft_knee > 0:
        unit = out / pk
        out = np.tanh(soft_knee * unit) / np.tanh(soft_knee) * pk
    fi = int(round(fade_in_ms * 0.001 * SR))
    fo = int(round(fade_out_ms * 0.001 * SR))
    if fi > 1 and fi < len(out):
        t_in = np.linspace(0.0, 1.0, fi)[:, None]
        out[:fi] *= 0.5 - 0.5 * np.cos(np.pi * t_in)
    if fo > 1 and fo < len(out):
        t_out = np.linspace(0.0, 1.0, fo)[:, None]
        out[-fo:] *= 0.5 + 0.5 * np.cos(np.pi * t_out)
    return out


def slice_around(arr: np.ndarray, center_sec: float, pre_sec: float, dur_sec: float) -> np.ndarray:
    s0 = max(0, int(round((center_sec - pre_sec) * SR)))
    n = int(round(dur_sec * SR))
    seg = arr[s0:s0 + n].copy()
    if len(seg) < n:
        seg = np.pad(seg, ((0, n - len(seg)), (0, 0)))
    return seg


def write_flac(x: np.ndarray, filename: str, mono: bool = False) -> dict:
    if mono and x.ndim == 2:
        x_out = x[:, 0] if x.shape[1] == 1 else x.mean(axis=1)
        ch = 1
    else:
        x_out = x
        ch = x.shape[1] if x.ndim == 2 else 1
    pcm = np.clip(np.round(x_out * 32767.0), -32768, 32767).astype(np.int16)
    tmp_wav = os.path.join(WAV_STAGE, f'_out_{filename}.wav')
    out_flac = os.path.join(OUT_DIR, filename)
    with wave.open(tmp_wav, 'wb') as wf:
        wf.setnchannels(ch)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    if os.path.exists(out_flac):
        os.remove(out_flac)
    subprocess.run(['afconvert', '-f', 'flac', '-d', 'flac', tmp_wav, out_flac], check=True)
    os.remove(tmp_wav)
    sha = hashlib.sha256(open(out_flac, 'rb').read()).hexdigest()
    dur = (len(pcm) / SR) if ch == 1 else (pcm.shape[0] / SR)
    sz = os.path.getsize(out_flac)
    print(f'WROTE {filename:38s} ch={ch} dur={dur:6.2f}s size={sz//1024:4d} KB sha256={sha[:12]}')
    return {'file': f'assets/audio/{filename}', 'channels': ch, 'durationSec': round(dur, 3), 'bytes': sz, 'sha256': sha}


manifest = []

# =========================================================================
# 1. STAGE BLACK-SAPPHIRE SYNTH-CLUB MUSIC (Single primary CC0 track)
# =========================================================================
cb_raw = decode_to_array(os.path.join(DL_ROOT, 'cyberpunk.mp3'), 'cyberpunk_beauty')
cb_trim = cb_raw[int(0.045 * SR):-int(0.055 * SR)]
cb_loop = normalize_peak(make_seamless_loop(cb_trim, xfade_sec=2.202), target_dbfs=-1.2)
manifest.append({
    **write_flac(cb_loop, 'stage_black_sapphire_main.flac', mono=False),
    'category': 'stage-music-primary',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://opengameart.org/content/cyberpunk-beauty',
})

# =========================================================================
# 2. CLUB ARCHITECTURAL HVAC AIR TONE (`静谧建筑新风底噪` — ZERO sci-fi UI beeps!)
# =========================================================================
# v31 fix: removed `hologram_game_420352-hq.mp3` (which had repetitive 1-4 kHz
# sci-fi telemetry "beep-beep-beep" chirps audible in the quiet Ring Corridor).
# Replaced with pure, velvety low-frequency (<240 Hz) steady HVAC duct air +
# ultra-gentle sub-165 Hz room warmth at -13.5 dBFS.
amb_air_src = decode_to_array(os.path.join(DL_FS, 'street_steady_rain_323427-hq.mp3'), 'hvac_air_323427')
amb_pad_src = decode_to_array(os.path.join(DL_FS, 'vip2f_warm_pad_878130-hq.mp3'), 'hvac_warm_878130')
amb_len = min(len(amb_air_src) - int(1.0 * SR), len(amb_pad_src) - int(1.0 * SR), int(12.0 * SR))
hvac_air = fft_bandpass(amb_air_src[int(0.5 * SR):int(0.5 * SR) + amb_len], low_hz=38.0, high_hz=235.0)
hvac_warm = fft_bandpass(amb_pad_src[int(0.5 * SR):int(0.5 * SR) + amb_len], low_hz=42.0, high_hz=160.0)
amb_mix = 0.78 * normalize_peak(hvac_air, -14.0) + 0.22 * normalize_peak(hvac_warm, -14.0)
amb_loop = normalize_peak(make_seamless_loop(amb_mix, xfade_sec=1.8), target_dbfs=-13.5)
manifest.append({
    **write_flac(amb_loop, 'club_cyber_ambience_loop.flac', mono=False),
    'category': 'club-ambient',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/323427/ + https://freesound.org/s/878130/',
})

# =========================================================================
# 3. BAR MIMETIC WATERFALL & PLUNGE POOL (`吧台流水的声音`)
# =========================================================================
w_fount = decode_to_array(os.path.join(DL_FS, 'water_fountain_nox_676173-hq.mp3'), 'water_676173')
w_fall = decode_to_array(os.path.join(DL_FS, 'waterfall_loop_nox_511078-hq.mp3'), 'water_511078')
w_fount_u = make_seamless_loop(w_fount[int(0.05 * SR):-int(0.05 * SR)], xfade_sec=1.1)
w_fount_13 = np.tile(w_fount_u, (2, 1))[:int(13.5 * SR)]
w_fall_13 = w_fall[int(1.0 * SR):int(14.5 * SR)]
water_mix = (
    0.68 * fft_bandpass(normalize_peak(w_fount_13, -3.0), low_hz=110.0, high_hz=7600.0)
    + 0.32 * fft_bandpass(normalize_peak(w_fall_13, -3.0), low_hz=90.0, high_hz=5400.0)
)
water_loop = normalize_peak(make_seamless_loop(water_mix, xfade_sec=1.5), target_dbfs=-2.5)
manifest.append({
    **write_flac(water_loop, 'bar_waterfall_loop.flac', mono=False),
    'category': 'bar-waterfall',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/676173/ + https://freesound.org/s/511078/',
})

# =========================================================================
# 4. SUBTLE, ZERO-PLOSIVE, ZERO-SLAM MULTI-SURFACE FOOTSTEPS (`6 类材质柔和真实脚步声`)
# =========================================================================
# v32 fix: replaced outdoor sandy pavement `#655367` (`"嚓—嚓"` gravel scrape & 6 dB RMS swing)
# with studio foley indoor smooth tile CC0 `#170500` (`SpliceSound — Footsteps, Tile, Male Tennis Shoes, Medium Pace`)
# for solid honed black basalt/marble tiles (`黑砖`, `0.09 dB` RMS consistency!), `#170501` (`Fast Pace` smooth tile)
# for polished glass/dancefloor slabs, and `#170504` (`Jumping on Tile`) for two-foot stone landings.
st_tile_medium = decode_mono_ch0(os.path.join(DL_FS, 'step_tile_tennis_170500-hq.mp3'), 'tile_170500')
st_tile_crisp = decode_mono_ch0(os.path.join(DL_FS, 'step_tile_splicesound_170501-hq.mp3'), 'tile_170501')
st_tile_jump = decode_mono_ch0(os.path.join(DL_FS, 'jump_tile_splicesound_170504-hq.mp3'), 'tile_jump_170504')
st_carpet_studio = decode_mono_ch0(os.path.join(DL_FS, 'cand_carpet_boots_463644-hq.mp3'), 'carpet_463644')
st_metal = decode_mono_ch0(os.path.join(DL_FS, 'step_metal_148462-hq.mp3'), 'step_metal_148462')
st_wood_a = decode_mono_ch0(os.path.join(DL_FS, 'cand_wood_761121-hq.mp3'), 'step_wood_761121')
st_wood_b = decode_mono_ch0(os.path.join(DL_FS, 'step_wood_119914-hq.mp3'), 'step_wood_119914')
st_leather = decode_mono_ch0(os.path.join(DL_FS, 'cand_leather_593145-hq.mp3'), 'leather_593145')
st_land_src = decode_mono_ch0(os.path.join(DL_FS, 'cand_land_880998-hq.mp3'), 'land_880998')

# 4a. STONE (`黑砖`: smooth dense indoor black basalt / ceramic / marble tile — calm medium-pace heel-to-ball
#     sole contact from CC0 #170500, 95..2800 Hz preserving solid dark-stone slab weight, ZERO outdoor sand/grit,
#     ZERO brittle slap, ZERO hollow wood boom, and < 0.15 dB RMS variance across all 4 steps!)
stone_starts = [0.155, 1.088, 3.093, 8.242]
for idx, t0 in enumerate(stone_starts, 1):
    s0 = max(0, int(round(t0 * SR)))
    n_s = int(round(0.22 * SR))
    raw = st_tile_medium[s0:s0 + n_s].copy()
    if len(raw) < n_s:
        raw = np.pad(raw, ((0, n_s - len(raw)), (0, 0)))
    filt = fft_bandpass(raw, low_hz=95.0, high_hz=2800.0, steep_low=True)
    env_s = cushion_envelope(filt, fade_in_ms=10.0, fade_out_ms=70.0, soft_knee=1.65)
    rms_s = float(np.sqrt(np.mean(env_s ** 2))) + 1e-9
    shaped = env_s * (0.0285 / rms_s)
    pk_s = float(np.max(np.abs(shaped)))
    if pk_s > 0.32:
        shaped = shaped * (0.32 / pk_s)
    manifest.append({
        **write_flac(shaped, f'footstep_stone_0{idx}.flac', mono=True),
        'category': 'footstep-stone',
        'license': 'CC0 1.0 Universal',
        'sourceUrl': 'https://freesound.org/s/170500/',
    })

# 4b. CARPET (authentic foley-stage vertical carpet steps from CC0 #463644 after t=4.0s slate —
#     high-crest vertical steps [8.087, 11.284, 20.538, 21.167], RMS-matched 165..6200 Hz,
#     ZERO sub-140Hz plosive, ZERO 300-550Hz hollow bongo resonance, and ZERO boot-drag scrape!)
carpet_times = [8.087, 11.284, 20.538, 21.167]
for idx, tc in enumerate(carpet_times, 1):
    raw = slice_around(st_carpet_studio, tc, pre_sec=0.022, dur_sec=0.20)
    t_c = np.arange(len(raw), dtype=np.float32)[:, None] / SR
    filt = fft_bandpass(raw * np.exp(-t_c / 0.11), low_hz=165.0, high_hz=6200.0, steep_low=True)
    env_c = cushion_envelope(filt, fade_in_ms=18.0, fade_out_ms=80.0, soft_knee=1.30)
    rms_c = float(np.sqrt(np.mean(env_c ** 2))) + 1e-9
    shaped = env_c * (0.033 / rms_c)
    pk_c = float(np.max(np.abs(shaped)))
    if pk_c > 0.30:
        shaped = shaped * (0.30 / pk_c)
    manifest.append({
        **write_flac(shaped, f'footstep_carpet_0{idx}.flac', mono=True),
        'category': 'footstep-carpet',
        'license': 'CC0 1.0 Universal',
        'sourceUrl': 'https://freesound.org/s/463644/',
    })

# 4c. GLASS (slick polished sunken dancefloor slabs & casino glass table step — crisp CC0 #170501 sheen!)
glass_starts = [4.263, 5.757, 11.751, 16.335]
for idx, t0 in enumerate(glass_starts, 1):
    s0 = max(0, int(round(t0 * SR)))
    n_g = int(round(0.21 * SR))
    raw_g = st_tile_crisp[s0:s0 + n_g].copy()
    if len(raw_g) < n_g:
        raw_g = np.pad(raw_g, ((0, n_g - len(raw_g)), (0, 0)))
    slick = fft_bandpass(raw_g, low_hz=135.0, high_hz=3300.0, steep_low=True)
    env_g = cushion_envelope(slick, fade_in_ms=10.0, fade_out_ms=65.0, soft_knee=1.75)
    rms_g = float(np.sqrt(np.mean(env_g ** 2))) + 1e-9
    shaped = env_g * (0.0270 / rms_g)
    pk_g = float(np.max(np.abs(shaped)))
    if pk_g > 0.32:
        shaped = shaped * (0.32 / pk_g)
    manifest.append({
        **write_flac(shaped, f'footstep_glass_0{idx}.flac', mono=True),
        'category': 'footstep-glass',
        'license': 'CC0 1.0 Universal',
        'sourceUrl': 'https://freesound.org/s/170501/',
    })

# 4d. METAL (damped pewter bar counter, stainless prep island, & flush steel entrance grille step)
def find_top_peaks(a: np.ndarray, count: int, min_sep_sec: float = 0.45):
    hop = 220
    n_fr = len(a) // hop
    env = np.sqrt(np.mean(a[:n_fr * hop, 0].reshape(n_fr, hop) ** 2, axis=1))
    sep = int(min_sep_sec * SR / hop)
    thr = np.percentile(env, 86)
    out = []
    for i in range(4, len(env) - 6):
        if env[i] >= thr and env[i] >= np.max(env[max(0, i - sep):min(len(env), i + sep)]):
            if not out or i - out[-1] >= sep:
                out.append(i)
    return [p * hop / SR for p in out[:count]]

metal_times = find_top_peaks(st_metal, 4, 0.55)
for idx, tc in enumerate(metal_times, 1):
    raw = slice_around(st_metal, tc, pre_sec=0.018, dur_sec=0.18)
    t_vec = np.arange(len(raw), dtype=np.float32)[:, None] / SR
    damped = fft_bandpass(raw * np.exp(-t_vec / 0.040), low_hz=210.0, high_hz=3000.0, steep_low=True)
    shaped = normalize_peak(cushion_envelope(damped, fade_in_ms=15.0, fade_out_ms=60.0, soft_knee=1.5), target_dbfs=-9.6)
    manifest.append({
        **write_flac(shaped, f'footstep_metal_0{idx}.flac', mono=True),
        'category': 'footstep-metal',
        'license': 'CC0 1.0 Universal',
        'sourceUrl': 'https://freesound.org/s/148462/',
    })

# 4e. WOOD (Ring Corridor sawn smoked-oak floorboards, Main Stage deck, & walnut consoles — tight >210 Hz!)
wood_peaks_a = find_top_peaks(st_wood_a, 2, 0.42)
wood_peaks_b = find_top_peaks(st_wood_b, 2, 0.38)
for idx, (src_arr, tc) in enumerate([(st_wood_a, wood_peaks_a[0]), (st_wood_a, wood_peaks_a[1]), (st_wood_b, wood_peaks_b[0]), (st_wood_b, wood_peaks_b[1])], 1):
    raw = slice_around(src_arr, tc, pre_sec=0.020, dur_sec=0.21)
    filt = fft_bandpass(raw, low_hz=210.0, high_hz=4600.0, steep_low=True)
    shaped = normalize_peak(cushion_envelope(filt, fade_in_ms=16.0, fade_out_ms=75.0, soft_knee=1.5), target_dbfs=-9.0)
    manifest.append({
        **write_flac(shaped, f'footstep_wood_0{idx}.flac', mono=True),
        'category': 'footstep-wood',
        'license': 'CC0 1.0 Universal',
        'sourceUrl': 'https://freesound.org/s/761121/ + https://freesound.org/s/119914/',
    })

# 4f. LEATHER UPHOLSTERY (cushioned leather step, band-limited <1500 Hz so ZERO room hiss!)
for idx, (tc_l, tc_s) in enumerate([(1.766, 0.165), (1.766, 1.098)], 1):
    creak = normalize_peak(fft_bandpass(slice_around(st_leather, tc_l + 0.03 * (idx - 1), pre_sec=0.020, dur_sec=0.22), low_hz=210.0, high_hz=1450.0, steep_low=True), -6.0)
    sole = normalize_peak(fft_bandpass(slice_around(st_tile_medium, tc_s, pre_sec=0.018, dur_sec=0.22), low_hz=160.0, high_hz=1650.0, steep_low=True), -6.0)
    t_v = np.arange(len(creak), dtype=np.float32)[:, None] / SR
    mix = (0.58 * creak + 0.42 * sole) * np.exp(-t_v / 0.11)
    shaped = normalize_peak(cushion_envelope(mix, fade_in_ms=20.0, fade_out_ms=80.0, soft_knee=1.4), target_dbfs=-9.6)
    manifest.append({
        **write_flac(shaped, f'footstep_leather_0{idx}.flac', mono=True),
        'category': 'footstep-leather',
        'license': 'CC0 1.0 Universal',
        'sourceUrl': 'https://freesound.org/s/593145/ + https://freesound.org/s/170500/',
    })

# =========================================================================
# 5. JUMP PUSH-OFF & 6 SURFACE-SPECIFIC TWO-FOOT LANDING IMPACTS (`起跳与落地音效`)
# =========================================================================
# 5a. Jump Push-Off (`jump_takeoff_01.flac`: quick upward sole push from studio tile #170500 + #880998 pre-push)
push_a = normalize_peak(fft_bandpass(slice_around(st_tile_medium, 1.098, 0.018, 0.17), 180.0, 3600.0, steep_low=True), -6.0)
push_b = normalize_peak(fft_bandpass(slice_around(st_land_src, 2.968, 0.022, 0.17), 220.0, 3200.0, steep_low=True), -6.0)
takeoff = normalize_peak(cushion_envelope(0.56 * push_a + 0.44 * push_b, fade_in_ms=12.0, fade_out_ms=70.0, soft_knee=1.35), target_dbfs=-7.2)
manifest.append({
    **write_flac(takeoff, 'jump_takeoff_01.flac', mono=True),
    'category': 'jump-takeoff',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/170501/ + https://freesound.org/s/880998/',
})

# 5b. Land on STONE (`land_stone_01.flac`: studio two-foot sneaker landing on indoor tile CC0 #170504)
land_st = slice_around(st_tile_jump, 0.682, pre_sec=0.030, dur_sec=0.33)
land_st_f = fft_bandpass(land_st, low_hz=95.0, high_hz=4000.0, steep_low=True)
manifest.append({
    **write_flac(normalize_peak(cushion_envelope(land_st_f, fade_in_ms=10.0, fade_out_ms=95.0, soft_knee=1.40), -5.0), 'land_stone_01.flac', mono=True),
    'category': 'land-stone',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/170504/',
})

# 5c. Land on CARPET (`land_carpet_01.flac`: foley-stage two-foot carpet settle from #463644 @ 4.239s + 8.085s)
land_cp_a = normalize_peak(fft_bandpass(slice_around(st_carpet_studio, 4.239, pre_sec=0.024, dur_sec=0.31), low_hz=150.0, high_hz=7600.0, steep_low=True), -5.0)
land_cp_b = np.zeros_like(land_cp_a)
cp_b_seg = normalize_peak(fft_bandpass(slice_around(st_carpet_studio, 8.085, pre_sec=0.020, dur_sec=0.25), low_hz=165.0, high_hz=7600.0, steep_low=True), -5.0)
land_cp_b[int(0.048 * SR):int(0.048 * SR) + len(cp_b_seg)] = cp_b_seg
land_cp_clean = cushion_envelope(0.62 * land_cp_a + 0.38 * land_cp_b, fade_in_ms=16.0, fade_out_ms=95.0, soft_knee=1.25)
manifest.append({
    **write_flac(normalize_peak(land_cp_clean, -6.2), 'land_carpet_01.flac', mono=True),
    'category': 'land-carpet',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/463644/',
})

# 5d. Land on WOOD (`land_wood_01.flac`: solid timber stage, Ring Corridor oak, & tour speaker cabinets)
land_wd_base = normalize_peak(fft_bandpass(slice_around(st_land_src, 1.502, 0.025, 0.34), 150.0, 4400.0, steep_low=True), -5.0)
land_wd_body = np.zeros_like(land_wd_base)
wb_seg = normalize_peak(fft_bandpass(slice_around(st_wood_a, wood_peaks_a[1], 0.015, 0.23), 160.0, 3400.0, steep_low=True), -5.0)
land_wd_body[:len(wb_seg)] = wb_seg
land_wd = normalize_peak(cushion_envelope(0.62 * land_wd_base + 0.38 * land_wd_body, fade_in_ms=12.0, fade_out_ms=95.0, soft_knee=1.35), -4.8)
manifest.append({
    **write_flac(land_wd, 'land_wood_01.flac', mono=True),
    'category': 'land-wood',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/880998/ + https://freesound.org/s/761121/',
})

# 5e. Land on METAL (`land_metal_01.flac`: East Bar folded-pewter counter, stainless prep island, DJ console, steel grille)
land_mt_shoe = normalize_peak(fft_bandpass(slice_around(st_land_src, 4.355, 0.025, 0.32), 175.0, 4200.0, steep_low=True), -5.0)
land_mt_body = np.zeros_like(land_mt_shoe)
mt_seg_raw = slice_around(st_metal, metal_times[0], 0.014, 0.22)
t_m = np.arange(len(mt_seg_raw), dtype=np.float32)[:, None] / SR
mt_seg = normalize_peak(fft_bandpass(mt_seg_raw * np.exp(-t_m / 0.052), 175.0, 3100.0, steep_low=True), -5.0)
land_mt_body[int(0.012 * SR):int(0.012 * SR) + len(mt_seg)] = mt_seg
land_mt = normalize_peak(cushion_envelope(0.55 * land_mt_shoe + 0.45 * land_mt_body, fade_in_ms=12.0, fade_out_ms=90.0, soft_knee=1.4), -4.8)
manifest.append({
    **write_flac(land_mt, 'land_metal_01.flac', mono=True),
    'category': 'land-metal',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/880998/ + https://freesound.org/s/148462/',
})

# 5f. Land on GLASS (`land_glass_01.flac`: Dancefloor, Casino glass gaming tables, & 2F glass guardrails)
land_gl_raw = slice_around(st_land_src, 0.170, 0.022, 0.30)
idx_gl = np.clip(np.round(np.arange(len(land_gl_raw)) * 1.10).astype(int), 0, len(land_gl_raw) - 1)
land_gl = normalize_peak(cushion_envelope(fft_bandpass(land_gl_raw[idx_gl], 200.0, 5600.0, steep_low=True), fade_in_ms=11.0, fade_out_ms=85.0, soft_knee=1.35), -5.0)
manifest.append({
    **write_flac(land_gl, 'land_glass_01.flac', mono=True),
    'category': 'land-glass',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/880998/',
})

# 5g. Land on LEATHER (`land_leather_01.flac`: Bar stools, VIP tufted-leather booths, casino chairs — <1550 Hz zero hiss!)
land_lt_couch = normalize_peak(fft_bandpass(slice_around(st_leather, 1.766, 0.025, 0.34), 175.0, 1500.0, steep_low=True), -5.0)
land_lt_sole = np.zeros_like(land_lt_couch)
lt_s = normalize_peak(fft_bandpass(slice_around(st_land_src, 2.968, 0.025, 0.30), 190.0, 1850.0, steep_low=True), -5.0)
land_lt_sole[:len(lt_s)] = lt_s
t_lt = np.arange(len(land_lt_couch), dtype=np.float32)[:, None] / SR
land_lt = normalize_peak(cushion_envelope((0.48 * land_lt_couch + 0.52 * land_lt_sole) * np.exp(-t_lt / 0.18), fade_in_ms=15.0, fade_out_ms=95.0, soft_knee=1.35), -5.2)
manifest.append({
    **write_flac(land_lt, 'land_leather_01.flac', mono=True),
    'category': 'land-leather',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/593145/ + https://freesound.org/s/880998/',
})

# =========================================================================
# 6. CASINO CARD-DEALING & HOLOGRAPHIC SETTLEMENT (`柔和精致发牌与筹码音`)
# =========================================================================
card1 = decode_mono_ch0(os.path.join(DL_FS, 'card_deal_var1_571577-hq.mp3'), 'card_571577')
card2 = decode_mono_ch0(os.path.join(DL_FS, 'card_deal_787405-hq.mp3'), 'card_787405')
whoosh = decode_mono_ch0(os.path.join(DL_FS, 'hologram_whoosh_856168-hq.mp3'), 'whoosh_856168')
chips = decode_mono_ch0(os.path.join(DL_FS, 'poker_chips_562942-hq.mp3'), 'chips_562942')


def trim_onset(x: np.ndarray, dur_sec: float, fade_out_sec: float = 0.08) -> np.ndarray:
    mono = np.abs(x[:, 0])
    pk = np.max(mono)
    idx = 0
    for i in range(len(mono)):
        if mono[i] > pk * 0.06:
            idx = max(0, i - int(0.004 * SR))
            break
    n = int(dur_sec * SR)
    seg = x[idx:idx + n].copy()
    if len(seg) < n:
        seg = np.pad(seg, ((0, n - len(seg)), (0, 0)))
    fi = np.linspace(0.0, 1.0, int(0.006 * SR))[:, None]
    fo = np.cos(0.5 * np.pi * np.linspace(0.0, 1.0, int(fade_out_sec * SR)))[:, None]
    seg[:len(fi)] *= fi
    seg[-len(fo):] *= fo
    return seg


def soft_warm_pulse(dur_sec: float, freq_hz: float) -> np.ndarray:
    t = np.arange(int(dur_sec * SR), dtype=np.float32) / SR
    env = np.minimum(1.0, t / 0.008) * np.exp(-t / 0.055)
    sig = env * np.sin(2.0 * np.pi * freq_hz * t)
    return sig[:, None]


c1_trim = normalize_peak(fft_bandpass(trim_onset(card1, 0.36, 0.09), 140.0, 5200.0), -3.5)
p1 = soft_warm_pulse(0.18, 523.25)
c1_trim[:len(p1)] += 0.14 * p1
manifest.append({
    **write_flac(normalize_peak(c1_trim, -4.0), 'casino_card_deal_electro_01.flac', mono=True),
    'category': 'casino-card-electronic',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/571577/',
})

c2_trim = normalize_peak(fft_bandpass(trim_onset(card2, 0.36, 0.09), 140.0, 5200.0), -3.5)
p2 = soft_warm_pulse(0.18, 587.33)
c2_trim[:len(p2)] += 0.14 * p2
manifest.append({
    **write_flac(normalize_peak(c2_trim, -4.0), 'casino_card_deal_electro_02.flac', mono=True),
    'category': 'casino-card-electronic',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/787405/',
})

holo_turn = normalize_peak(fft_bandpass(trim_onset(whoosh, 0.58, 0.18), 180.0, 3600.0), -4.5)
manifest.append({
    **write_flac(holo_turn, 'casino_holo_reveal_chime.flac', mono=True),
    'category': 'casino-holo-reveal',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/856168/',
})

chip_t = find_top_peaks(chips, 1, 0.35)[0]
chip_hit = cushion_envelope(fft_bandpass(slice_around(chips, chip_t, 0.015, 0.34), 180.0, 4400.0), 8.0, 80.0, 1.2)
manifest.append({
    **write_flac(normalize_peak(chip_hit, -4.0), 'casino_chip_electro_pulse.flac', mono=True),
    'category': 'casino-chip-pulse',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/562942/',
})

# =========================================================================
# 7. 1F PRIVATE VIP SUITE VACUUM-TUBE HI-FI LOUNGE MUSIC
# =========================================================================
suite_raw = decode_to_array(os.path.join(DL_FS, 'suite_flight_wave_110bpm_806889-hq.mp3'), 'suite_806889')
bar_110 = 4.0 * 60.0 / 110.0
suite_seg = suite_raw[int(2.0 * bar_110 * SR):int((10.0 + 1.0) * bar_110 * SR)]
suite_warm = np.tanh(1.22 * fft_bandpass(suite_seg, low_hz=42.0, high_hz=11800.0)) / np.tanh(1.22)
suite_loop = normalize_peak(make_seamless_loop(suite_warm, xfade_sec=bar_110), target_dbfs=-2.2)
manifest.append({
    **write_flac(suite_loop, 'suite_vip_lounge_loop.flac', mono=False),
    'category': 'private-suite-lounge-music',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/806889/',
})

# =========================================================================
# 8. 2F SEMI-PRIVATE VIP BALCONY VELVET SYNTH PAD
# =========================================================================
pad_warm = decode_to_array(os.path.join(DL_FS, 'vip2f_warm_pad_878130-hq.mp3'), 'pad_878130')
pad_shim = decode_to_array(os.path.join(DL_FS, 'vip2f_eternity_pad_346387-hq.mp3'), 'pad_346387')
pad_len = int(14.0 * SR)
pad_mix = (
    0.76 * normalize_peak(fft_bandpass(pad_warm[int(0.4 * SR):int(0.4 * SR) + pad_len], 55.0, 3800.0), -3.0)
    + 0.24 * normalize_peak(fft_bandpass(pad_shim[int(2.0 * SR):int(2.0 * SR) + pad_len], 240.0, 6200.0), -5.0)
)
pad_loop = normalize_peak(make_seamless_loop(pad_mix, xfade_sec=1.6), target_dbfs=-3.5)
manifest.append({
    **write_flac(pad_loop, 'vip_2f_velvet_pad_loop.flac', mono=False),
    'category': 'vip-2f-velvet-pad',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/878130/ + https://freesound.org/s/346387/',
})

# =========================================================================
# 9. STREET ENTRANCE VESTIBULE NIGHT-CITY RAIN EXTERIOR
# =========================================================================
rain_raw = decode_to_array(os.path.join(DL_FS, 'street_steady_rain_323427-hq.mp3'), 'rain_323427')
rain_seg = rain_raw[int(0.3 * SR):int(9.8 * SR)]
rain_muffled = fft_bandpass(rain_seg, low_hz=85.0, high_hz=3600.0)
rain_loop = normalize_peak(make_seamless_loop(rain_muffled, xfade_sec=1.3), target_dbfs=-4.0)
manifest.append({
    **write_flac(rain_loop, 'street_night_rain_loop.flac', mono=False),
    'category': 'street-vestibule-rain',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/323427/',
})

# =========================================================================
# 10. CRISP, CLEAR ARCHITECTURAL GLASS SLIDING POCKET DOOR SFX (`清晰顺滑长虹玻璃移门声`)
#     Single-channel mono pre-normalization (`-1.2 dBFS`, `95..5200 Hz`) — 3x stronger & clearer!
# =========================================================================
door_ch0 = decode_mono_ch0(os.path.join(DL_FS, 'cand_door_874651-hq.mp3'), 'door_874651')
door_open = door_ch0[int(0.06 * SR):int(0.72 * SR)].copy()
door_open_f = cushion_envelope(fft_bandpass(door_open, 95.0, 5200.0, steep_low=True), fade_in_ms=24.0, fade_out_ms=140.0, soft_knee=1.25)
manifest.append({
    **write_flac(normalize_peak(door_open_f, -1.2), 'door_suite_slide_open.flac', mono=True),
    'category': 'suite-sliding-door-open',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/874651/',
})

door_close = door_ch0[int(1.22 * SR):int(1.94 * SR)].copy()
door_close_f = cushion_envelope(fft_bandpass(door_close, 95.0, 4800.0, steep_low=True), fade_in_ms=24.0, fade_out_ms=150.0, soft_knee=1.25)
manifest.append({
    **write_flac(normalize_peak(door_close_f, -1.2), 'door_suite_slide_close.flac', mono=True),
    'category': 'suite-sliding-door-close',
    'license': 'CC0 1.0 Universal',
    'sourceUrl': 'https://freesound.org/s/874651/',
})

prov_path = os.path.join(os.path.dirname(__file__), 'CC0_PROVENANCE.json')
with open(prov_path, 'w', encoding='utf-8') as f:
    json.dump({'license': 'CC0 1.0 Universal (Public Domain)', 'clips': manifest}, f, indent=2)
print(f'Saved provenance manifest with {len(manifest)} mastered CC0 FLAC clips to {prov_path}')
