"""build_asr.py + a music style chosen per clip (tools/music_styles.py). Same flags as build_asr.py.

script.json:  "music_style": "fun" | "quirky" | "chill" | "warm" | "tense" | "mystery" | "epic"
A line may also carry "music_style" to switch style from that line on.
Pick the style from the clip's storytelling tone (see music_styles.py docstring)."""
import sys, os, glob, runpy
S = glob.glob('/root/.claude/skills/synced/*/pixel-explainer-reels')[0]
sys.path.insert(0, S + '/scripts')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B, music_styles

_ctx = {}
_load, _timeline = B.load_project, B.timeline


def load_project(p):
    script, mod = _load(p)
    _ctx['script'] = script; _ctx['dir'] = p
    return script, mod


def timeline(script, words, dur):
    r = _timeline(script, words, dur)
    _ctx['starts'] = r[0]
    return r


def build_music(total, modes):
    sc = _ctx.get('script', {})
    if sc.get('music_file'):
        # external music track (e.g. an AI-made instrumental), added 2026-12-14 for clips/under30-rich.
        # script.json: "music_file": "music.mp3" (relative to the clip), optional "music_db" (default -31
        # = same bed level as the chiptune styles; e.g. -26 for a music-forward emotional clip), "music_fade" s.
        import subprocess, numpy as np
        mf = sc['music_file'] if os.path.isabs(sc['music_file']) else os.path.join(_ctx['dir'], sc['music_file'])
        SR = B.SX.SR
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mf, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                             capture_output=True, check=True).stdout
        m = np.frombuffer(raw, np.float32).astype(np.float64)
        N = int(SR * total); out = np.zeros(N); out[:min(N, len(m))] = m[:N]
        fo = min(N, int(SR * float(sc.get('music_fade', 2.5))))
        if fo: out[-fo:] *= np.linspace(1, 0, fo)
        _ctx['music_id'] = id(out); _ctx['music_off'] = float(sc.get('music_db', -31)) + 31
        print(f"music file: {mf} at {sc.get('music_db', -31)} dB", file=sys.stderr)
        return out
    style = sc.get('music_style', 'fun')
    starts = _ctx.get('starts', [])
    changes = [(starts[i], ln['music_style']) for i, ln in enumerate(sc.get('lines', []))
               if ln.get('music_style') and i < len(starts)]
    print(f"music style: {style}" + (f" + changes {changes}" if changes else ""), file=sys.stderr)
    return music_styles.build_music(total, modes, style, changes)


B.load_project, B.timeline = load_project, timeline
B.SX.build_music = build_music
_rms = B.SX.rms_db


def _rms_db(x):  # lets "music_db" move the external music bed (build_audio normalises music to -31 dB)
    r = _rms(x)
    return r - _ctx['music_off'] if id(x) == _ctx.get('music_id') else r


B.SX.rms_db = _rms_db
runpy.run_path(os.path.join(HERE, 'build_asr.py'), run_name='__main__')
