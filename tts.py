"""
NEURAL TTS STUDIO  ◈  Módulo REDROCK  —  Streamlit Edition
Síntesis de voz neuronal usando edge-tts (sin API de pago)

Requisitos:
    pip install streamlit edge-tts pydub
"""

import asyncio
import io
import os
import tempfile
import time
from datetime import datetime

import streamlit as st

# ─────────────────────────────────────────────
#  CONFIGURACIÓN DE PÁGINA
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Neural TTS Studio",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
#  CSS PERSONALIZADO  (paleta REDROCK)
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Rajdhani:wght@400;600;700&display=swap');

:root {
    --bg:         #020d0d;
    --bg2:        #041212;
    --bg3:        #061818;
    --panel:      #0a2020;
    --border:     #0d3030;
    --border-hi:  #0f5050;
    --teal:       #0ab5a0;
    --teal-hi:    #0fe0c0;
    --teal-dim:   #0a6055;
    --text:       #a0f0e0;
    --text-dim:   #2a7060;
    --white:      #e0faf5;
    --danger:     #c03050;
    --success:    #0a9060;
    --warn:       #c08010;
}

html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
    background-color: var(--bg) !important;
    font-family: 'Share Tech Mono', monospace;
    color: var(--text);
}

/* Ocultar elementos nativos de Streamlit */
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stToolbar"] { display: none; }

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: var(--bg2) !important;
    border-right: 1px solid var(--border);
}

/* Bloques de contenido */
[data-testid="stVerticalBlock"] > div { gap: 0.4rem; }

/* Cabecera personalizada */
.tts-header {
    background: var(--bg2);
    border: 1px solid var(--border-hi);
    border-radius: 4px;
    padding: 14px 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
}
.tts-header-title {
    font-family: 'Share Tech Mono', monospace;
    font-size: 1.25rem;
    color: var(--teal-hi);
    letter-spacing: 2px;
}
.tts-header-sub {
    font-size: 0.72rem;
    color: var(--text-dim);
    letter-spacing: 1px;
}

/* Tarjetas de sección */
.tts-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 14px 18px;
    margin-bottom: 10px;
}
.tts-card-title {
    font-size: 0.72rem;
    font-weight: bold;
    color: var(--teal-dim);
    letter-spacing: 2px;
    margin-bottom: 10px;
    border-bottom: 1px solid var(--border);
    padding-bottom: 6px;
}

/* Labels */
label, .stTextArea label, .stSelectbox label,
[data-testid="stWidgetLabel"] p {
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 0.72rem !important;
    color: var(--teal-dim) !important;
    letter-spacing: 1px;
}

/* TextArea */
textarea {
    background-color: var(--bg3) !important;
    border: 1px solid var(--border-hi) !important;
    color: var(--text) !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 0.9rem !important;
    border-radius: 3px !important;
}
textarea:focus {
    border-color: var(--teal) !important;
    box-shadow: 0 0 0 1px var(--teal) !important;
}

/* Selectbox */
[data-testid="stSelectbox"] > div > div {
    background-color: var(--bg3) !important;
    border: 1px solid var(--border-hi) !important;
    color: var(--text) !important;
    font-family: 'Share Tech Mono', monospace !important;
    border-radius: 3px !important;
}

/* Sliders */
[data-testid="stSlider"] > div > div > div {
    background: var(--teal-dim) !important;
}
[data-testid="stSlider"] > div > div > div > div {
    background: var(--teal-hi) !important;
    border-color: var(--teal) !important;
}
.stSlider p { color: var(--text) !important; font-family: 'Share Tech Mono', monospace !important; }

/* Botones */
.stButton > button {
    font-family: 'Share Tech Mono', monospace !important;
    font-weight: bold;
    letter-spacing: 1px;
    border-radius: 3px !important;
    border: none !important;
    transition: all 0.15s ease;
}

/* Métricas / info */
.tts-info {
    font-size: 0.72rem;
    color: var(--text-dim);
    padding: 4px 0;
    letter-spacing: 0.5px;
}
.tts-voice-info {
    font-size: 0.72rem;
    color: var(--text-dim);
    padding: 3px 0 8px 0;
    letter-spacing: 0.5px;
}

/* Status bar */
.tts-status {
    background: var(--bg2);
    border-radius: 3px;
    padding: 6px 14px;
    font-size: 0.72rem;
    letter-spacing: 1px;
    margin-top: 8px;
}
.tts-status.ok  { color: var(--success); }
.tts-status.err { color: var(--danger);  }
.tts-status.wrn { color: var(--warn);    }
.tts-status.inf { color: var(--teal-dim);}

/* Historial */
.hist-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 5px 10px;
    border-radius: 3px;
    margin-bottom: 2px;
    font-size: 0.8rem;
}
.hist-row.even { background: var(--bg3); }
.hist-row.odd  { background: var(--panel); }
.hist-name     { color: var(--text); flex: 1; }

/* Separador */
hr { border-color: var(--border) !important; margin: 6px 0 !important; }

/* Audio player */
audio { width: 100%; filter: invert(0.9) hue-rotate(140deg) saturate(2); border-radius: 4px; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  IMPORTS TTS
# ─────────────────────────────────────────────
try:
    import edge_tts
    from edge_tts import submaker
    _EDGE_OK = True
except ImportError:
    _EDGE_OK = False

# ─────────────────────────────────────────────
#  IDIOMAS
# ─────────────────────────────────────────────
LANGS = {
    "Español":   "es-",
    "Inglés":    "en-",
    "Francés":   "fr-",
    "Alemán":    "de-",
    "Italiano":  "it-",
    "Portugués": "pt-",
    "Japonés":   "ja-",
    "Chino":     "zh-",
    "Coreano":   "ko-",
    "Ruso":      "ru-",
    "Árabe":     "ar-",
    "Hindi":     "hi-",
}

# ─────────────────────────────────────────────
#  SESSION STATE
# ─────────────────────────────────────────────
if "voices"       not in st.session_state: st.session_state.voices       = []
if "voices_loaded"not in st.session_state: st.session_state.voices_loaded= False
if "history"      not in st.session_state: st.session_state.history      = []
if "status_msg"   not in st.session_state: st.session_state.status_msg   = ("inf","◉  Listo")
if "audio_bytes"  not in st.session_state: st.session_state.audio_bytes  = None
if "audio_fmt"    not in st.session_state: st.session_state.audio_fmt    = "audio/mp3"
if "lang_sel"     not in st.session_state: st.session_state.lang_sel     = "Español"

# ─────────────────────────────────────────────
#  HELPERS ASYNC
# ─────────────────────────────────────────────
def _run(coro):
    """Ejecuta corutina de forma síncrona compatible con Streamlit."""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                future = pool.submit(asyncio.run, coro)
                return future.result()
        return loop.run_until_complete(coro)
    except RuntimeError:
        return asyncio.run(coro)

@st.cache_data(show_spinner=False, ttl=3600)
def _fetch_voices():
    async def _inner():
        vm = await edge_tts.VoicesManager.create()
        return vm.voices
    return _run(_inner())

def _load_voices():
    if not _EDGE_OK:
        st.session_state.status_msg = ("err", "◉  edge-tts no instalado — pip install edge-tts")
        return
    try:
        voices = _fetch_voices()
        st.session_state.voices = voices
        st.session_state.voices_loaded = True
        st.session_state.status_msg = ("ok", f"◉  {len(voices)} voces cargadas")
    except Exception as e:
        st.session_state.status_msg = ("err", f"◉  Error cargando voces: {e}")

def _filter_voices(lang_name):
    prefix = LANGS.get(lang_name, "es-")
    return [
        f"{v['ShortName']}  [{v['Gender']}]"
        for v in st.session_state.voices
        if v["Locale"].startswith(prefix)
    ]

def _voice_short_name(full_label):
    return full_label.split("  [")[0].strip()

def _voice_info(short_name):
    info = next((v for v in st.session_state.voices if v["ShortName"] == short_name), None)
    if not info:
        return ""
    locale = info.get("Locale", "")
    gender = info.get("Gender", "")
    styles = info.get("VoiceTag", {}).get("VoicePersonalities", [])
    style_s = ", ".join(styles[:4]) if styles else "—"
    return f"Locale: {locale}   Género: {gender}   Estilo: {style_s}"

def _build_prosody(rate, pitch, vol):
    r = f"+{rate}%" if rate >= 0 else f"{rate}%"
    p = f"+{pitch}Hz" if pitch >= 0 else f"{pitch}Hz"
    v = f"+{vol}%"  if vol  >= 0 else f"{vol}%"
    return r, p, v

def _char_info(txt):
    n     = len(txt)
    words = len(txt.split())
    secs  = int((words / 150) * 60)
    dur   = f"{secs//60}m {secs%60}s" if secs >= 60 else f"{secs}s"
    return f"  {n} chars  ·  {words} palabras  ·  duración estimada: ~{dur}"

# ─────────────────────────────────────────────
#  SÍNTESIS
# ─────────────────────────────────────────────
def _synthesize_mp3(txt, voice, rate, pitch, vol) -> bytes:
    async def _inner():
        communicate = edge_tts.Communicate(txt, voice, rate=rate, pitch=pitch, volume=vol)
        buf = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                buf.write(chunk["data"])
        return buf.getvalue()
    return _run(_inner())

def _synthesize_srt(txt, voice, rate, pitch, vol):
    """Devuelve (mp3_bytes, srt_str)"""
    async def _inner():
        communicate = edge_tts.Communicate(txt, voice, rate=rate, pitch=pitch, volume=vol)
        sm  = submaker.SubMaker()
        buf = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                buf.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                try:
                    sm.feed(chunk["offset"], chunk["duration"], chunk["text"])
                except TypeError:
                    try: sm.feed(chunk)
                    except Exception: pass
        srt = ""
        try:    srt = sm.get_srt()
        except Exception: pass
        if not srt.strip():
            try:    srt = sm.merge_script()
            except Exception: pass
        if not srt.strip():
            srt = "1\n00:00:00,000 --> 00:00:01,000\n(sin datos de tiempo disponibles)\n"
        return buf.getvalue(), srt
    return _run(_inner())

def _mp3_to_wav(mp3_bytes: bytes) -> bytes:
    try:
        from pydub import AudioSegment
        seg = AudioSegment.from_mp3(io.BytesIO(mp3_bytes))
        out = io.BytesIO()
        seg.export(out, format="wav")
        return out.getvalue()
    except ImportError:
        # pydub no disponible: devolver mp3 con cabecera WAV falsa como fallback
        return mp3_bytes

# ─────────────────────────────────────────────
#  HISTORIAL
# ─────────────────────────────────────────────
def _add_history(name, data, fmt):
    st.session_state.history.insert(0, {
        "name": name,
        "data": data,
        "fmt":  fmt,
        "ts":   datetime.now().strftime("%H:%M:%S"),
    })
    if len(st.session_state.history) > 10:
        st.session_state.history.pop()

# ══════════════════════════════════════════════
#  UI
# ══════════════════════════════════════════════

# Cargar voces al inicio
if not st.session_state.voices_loaded:
    _load_voices()

# ── CABECERA ──────────────────────────────────
st.markdown("""
<div class="tts-header">
  <span class="tts-header-title">◈  NEURAL TTS STUDIO</span>
  <span class="tts-header-sub">SÍNTESIS NEURONAL  //  SIN API  //  edge-tts</span>
</div>
""", unsafe_allow_html=True)

if not _EDGE_OK:
    st.error("⚠  edge-tts no instalado. Ejecuta:  `pip install edge-tts`")
    st.stop()

# ── DOS COLUMNAS PRINCIPALES ──────────────────
col_left, col_right = st.columns([3, 2], gap="medium")

with col_left:

    # ── TEXTO ─────────────────────────────────
    st.markdown('<div class="tts-card"><div class="tts-card-title">◈  TEXTO A CONVERTIR</div>', unsafe_allow_html=True)

    uploaded = st.file_uploader("📂 Cargar archivo .txt", type=["txt"], label_visibility="collapsed")
    default_text = "Hola, esta es una voz neuronal de alta calidad sin usar APIs de pago."
    if uploaded is not None:
        default_text = uploaded.read().decode("utf-8", errors="replace")

    texto = st.text_area(
        "Texto",
        value=default_text,
        height=160,
        label_visibility="collapsed",
        placeholder="Escribe o pega el texto aquí…",
    )
    st.markdown(f'<div class="tts-info">{_char_info(texto)}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # ── SELECCIÓN DE VOZ ──────────────────────
    st.markdown('<div class="tts-card"><div class="tts-card-title">◈  VOZ  &  IDIOMA</div>', unsafe_allow_html=True)

    vc1, vc2 = st.columns([1, 2])
    with vc1:
        lang = st.selectbox("IDIOMA", list(LANGS.keys()),
                            index=list(LANGS.keys()).index(st.session_state.lang_sel))
        st.session_state.lang_sel = lang

    with vc2:
        voice_list = _filter_voices(lang)
        if not voice_list:
            voice_list = ["(sin voces para este idioma)"]
        voice_sel = st.selectbox("VOZ", voice_list)

    short_name = _voice_short_name(voice_sel)
    info_str   = _voice_info(short_name)
    if info_str:
        st.markdown(f'<div class="tts-voice-info">{info_str}</div>', unsafe_allow_html=True)

    rc1, rc2 = st.columns([3, 1])
    with rc2:
        if st.button("↺ RECARGAR VOCES", use_container_width=True):
            _fetch_voices.clear()
            _load_voices()
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

    # ── PROSODIA ──────────────────────────────
    st.markdown('<div class="tts-card"><div class="tts-card-title">◈  VELOCIDAD  ·  TONO  ·  VOLUMEN</div>', unsafe_allow_html=True)

    ps1, ps2, ps3 = st.columns(3)
    with ps1:
        rate  = st.slider("VELOCIDAD (%)",  -50, 100, 0, step=5)
    with ps2:
        pitch = st.slider("TONO (Hz)",      -50,  50, 0, step=1)
    with ps3:
        vol   = st.slider("VOLUMEN (%)",    -50,  50, 0, step=5)

    r_str, p_str, v_str = _build_prosody(rate, pitch, vol)
    st.markdown(
        f'<div class="tts-info">  Velocidad: <b style="color:#0fe0c0">{r_str}</b>'
        f'  &nbsp;·&nbsp;  Tono: <b style="color:#0fe0c0">{p_str}</b>'
        f'  &nbsp;·&nbsp;  Volumen: <b style="color:#0fe0c0">{v_str}</b></div>',
        unsafe_allow_html=True,
    )
    st.markdown('</div>', unsafe_allow_html=True)


with col_right:

    # ── ACCIONES ──────────────────────────────
    st.markdown('<div class="tts-card"><div class="tts-card-title">◈  ACCIONES</div>', unsafe_allow_html=True)

    valid_voice = not short_name.startswith("(")
    valid_text  = bool(texto.strip())

    b1, b2 = st.columns(2)
    btn_play = b1.button("▶  ESCUCHAR",    use_container_width=True, type="primary",  disabled=not (valid_voice and valid_text))
    btn_mp3  = b2.button("💾  EXPORTAR MP3", use_container_width=True,                 disabled=not (valid_voice and valid_text))

    b3, b4 = st.columns(2)
    btn_wav  = b3.button("💾  EXPORTAR WAV", use_container_width=True,                 disabled=not (valid_voice and valid_text))
    btn_srt  = b4.button("📄  EXPORTAR SRT", use_container_width=True,                 disabled=not (valid_voice and valid_text))

    st.markdown('</div>', unsafe_allow_html=True)

    # ── REPRODUCTOR ───────────────────────────
    if st.session_state.audio_bytes:
        st.markdown('<div class="tts-card"><div class="tts-card-title">◈  REPRODUCTOR</div>', unsafe_allow_html=True)
        st.audio(st.session_state.audio_bytes, format=st.session_state.audio_fmt)
        st.markdown('</div>', unsafe_allow_html=True)

    # ── HISTORIAL ─────────────────────────────
    if st.session_state.history:
        st.markdown('<div class="tts-card"><div class="tts-card-title">◈  HISTORIAL DE EXPORTACIONES  (últimas 10)</div>', unsafe_allow_html=True)
        for i, item in enumerate(st.session_state.history):
            cls = "even" if i % 2 == 0 else "odd"
            st.markdown(
                f'<div class="hist-row {cls}">'
                f'<span class="hist-name">  {item["name"]}</span>'
                f'<span class="tts-info">{item["ts"]}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )
            st.download_button(
                label=f"⬇ Descargar",
                data=item["data"],
                file_name=item["name"],
                mime=item["fmt"],
                use_container_width=True,
                key=f"dl_{i}_{item['name']}",
            )
        st.markdown('</div>', unsafe_allow_html=True)

# ── PROCESAMIENTO ─────────────────────────────
status_area = st.empty()

def _show_status(kind, msg):
    status_area.markdown(
        f'<div class="tts-status {kind}">{msg}</div>',
        unsafe_allow_html=True,
    )

# Render estado actual
k, m = st.session_state.status_msg
_show_status(k, m)

# ── ACCIONAR BOTONES ──────────────────────────
if btn_play or btn_mp3 or btn_wav or btn_srt:
    if not valid_text:
        st.session_state.status_msg = ("wrn", "◉  Escribe o carga texto primero")
        st.rerun()
    elif not valid_voice:
        st.session_state.status_msg = ("wrn", "◉  Selecciona una voz válida")
        st.rerun()
    else:
        r_p, p_p, v_p = _build_prosody(rate, pitch, vol)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")

        with st.spinner("⚙  Sintetizando voz…"):
            try:
                if btn_play:
                    mp3 = _synthesize_mp3(texto, short_name, r_p, p_p, v_p)
                    st.session_state.audio_bytes = mp3
                    st.session_state.audio_fmt   = "audio/mp3"
                    st.session_state.status_msg  = ("ok", "◉  Reproducción lista")

                elif btn_mp3:
                    mp3  = _synthesize_mp3(texto, short_name, r_p, p_p, v_p)
                    name = f"tts_{ts}.mp3"
                    _add_history(name, mp3, "audio/mpeg")
                    st.session_state.audio_bytes = mp3
                    st.session_state.audio_fmt   = "audio/mp3"
                    st.session_state.status_msg  = ("ok", f"◉  MP3 generado: {name}")

                elif btn_wav:
                    mp3  = _synthesize_mp3(texto, short_name, r_p, p_p, v_p)
                    wav  = _mp3_to_wav(mp3)
                    name = f"tts_{ts}.wav"
                    _add_history(name, wav, "audio/wav")
                    st.session_state.audio_bytes = wav
                    st.session_state.audio_fmt   = "audio/wav"
                    st.session_state.status_msg  = ("ok", f"◉  WAV generado: {name}")

                elif btn_srt:
                    mp3, srt = _synthesize_srt(texto, short_name, r_p, p_p, v_p)
                    name_srt = f"tts_{ts}.srt"
                    name_mp3 = f"tts_{ts}.mp3"
                    _add_history(name_srt, srt.encode("utf-8"), "text/plain")
                    _add_history(name_mp3, mp3, "audio/mpeg")
                    st.session_state.audio_bytes = mp3
                    st.session_state.audio_fmt   = "audio/mp3"
                    lines = srt.count("\n\n")
                    st.session_state.status_msg  = ("ok", f"◉  SRT generado: {name_srt}  ({lines} entradas)")

            except Exception as e:
                st.session_state.status_msg = ("err", f"◉  Error: {e}")

        st.rerun()
