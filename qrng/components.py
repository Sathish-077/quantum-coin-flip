"""Reusable HTML/CSS building blocks for the Streamlit dashboard.

Each helper returns one HTML string. The strings contain no newlines, so
Streamlit renders them as HTML blocks (not as code blocks).
"""

from __future__ import annotations

from html import escape

# ---------------------------------------------------------------------------
# Global stylesheet (injected once by app.py)
# ---------------------------------------------------------------------------
APP_CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
:root { --bg:#0b1020; --panel:#121a33; --line:rgba(148,163,184,.18); --line-strong:rgba(148,163,184,.34); --text:#e6edf7; --muted:#9fb0c9; --cyan:#22d3ee; --violet:#a78bfa; --pink:#f472b6; --gold:#fbbf24; --green:#34d399; }
html, body, .stApp, [data-testid="stAppViewContainer"] { font-family:'Inter', 'Segoe UI', system-ui, sans-serif; color:var(--text); }
.stApp { background: radial-gradient(1100px 560px at 8% -8%, rgba(34,211,238,.14), transparent 60%), radial-gradient(900px 520px at 102% 0%, rgba(167,139,250,.16), transparent 58%), #0b1020; }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 1.8rem; padding-bottom: 3.2rem; max-width: 1220px; }
h1, h2, h3, h4 { font-family:'Space Grotesk','Inter',sans-serif !important; letter-spacing:-0.01em; }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #0d1428 0%, #0a0f1e 100%); border-right: 1px solid var(--line); }
[data-testid="stSidebar"] > div:first-child { padding-top: 1.1rem; }
[data-testid="stSidebar"] div[role="radiogroup"] { gap: .3rem; width: 100%; }
[data-testid="stSidebar"] label[data-testid="stRadioOption"] { padding: .58rem .8rem; border-radius: .8rem; border: 1px solid transparent; width: 100%; margin: 0; transition: background .15s ease, border-color .15s ease, transform .15s ease; cursor: pointer; }
[data-testid="stSidebar"] label[data-testid="stRadioOption"]:hover { background: rgba(34,211,238,.08); border-color: rgba(34,211,238,.28); transform: translateX(2px); }
[data-testid="stSidebar"] label[data-testid="stRadioOption"][data-selected="true"] { background: linear-gradient(90deg, rgba(34,211,238,.16), rgba(167,139,250,.12)); border-color: rgba(34,211,238,.42); }
[data-testid="stSidebar"] label[data-testid="stRadioOption"] p { font-weight: 600; font-size: .94rem; color: var(--text); }
[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button { color: var(--muted); }
.stButton > button { border-radius: .85rem; font-weight: 700; font-family:'Space Grotesk','Inter',sans-serif; letter-spacing: .01em; transition: transform .15s ease, box-shadow .15s ease, filter .15s ease; min-height: 2.9rem; }
.stButton > button[kind="primary"] { background: linear-gradient(135deg, #22d3ee 0%, #818cf8 55%, #a78bfa 100%); color: #06101f; border: none; box-shadow: 0 10px 26px rgba(34,211,238,.25); }
.stButton > button[kind="primary"]:hover { filter: brightness(1.07); transform: translateY(-1px); box-shadow: 0 14px 30px rgba(129,140,248,.32); color: #06101f; }
.stButton > button[kind="primary"]:active, .stButton > button[kind="primary"]:focus:not(:active) { color: #06101f; border: none; }
.stButton > button[kind="secondary"] { background: rgba(148,163,184,.08); border: 1px solid var(--line-strong); color: var(--text); }
.stButton > button[kind="secondary"]:hover { border-color: rgba(34,211,238,.5); color: #e0f2fe; }
[data-testid="stSlider"] [role="slider"] { background: var(--cyan); }
[data-baseweb="select"] > div { background: rgba(148,163,184,.07); border-color: var(--line-strong); border-radius: .7rem; }
[data-testid="stRadio"] label p { font-weight: 600; }
[data-testid="stCaptionContainer"], .stCaption { color: var(--muted) !important; }
[data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: .9rem; overflow: hidden; }
[data-testid="stExpander"] { border: 1px solid var(--line); border-radius: .9rem; background: rgba(18,26,51,.6); }
[data-testid="stAlert"] { border-radius: .9rem; }
.hero { position: relative; overflow: hidden; border-radius: 1.6rem; padding: 2.4rem 2.5rem 2.2rem; background: radial-gradient(620px 300px at 88% 0%, rgba(167,139,250,.38), transparent 62%), radial-gradient(520px 280px at 0% 100%, rgba(34,211,238,.26), transparent 60%), linear-gradient(135deg, #151d3d 0%, #0c1226 100%); border: 1px solid rgba(148,163,184,.24); box-shadow: 0 24px 60px rgba(2,6,23,.45); margin-bottom: 1.6rem; }
.hero::after { content:""; position:absolute; right:-70px; top:-70px; width: 240px; height:240px; border-radius:50%; border: 1px solid rgba(34,211,238,.25); box-shadow: 0 0 0 26px rgba(34,211,238,.05), 0 0 0 54px rgba(167,139,250,.05); }
.hero h1 { font-size: clamp(2.1rem, 4.2vw, 3.2rem); line-height: 1.05; margin: 0 0 .45rem; background: linear-gradient(95deg, #f8fafc 10%, #a5f3fc 50%, #c4b5fd 92%); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; color: #f8fafc; }
.hero-sub { font-family:'Space Grotesk',sans-serif; font-size: clamp(1.05rem, 2vw, 1.35rem); font-weight: 600; color: #c7d2fe; margin: 0 0 .7rem; }
.hero-lead { max-width: 760px; color: #cbd5e1; font-size: 1.02rem; line-height: 1.65; margin: 0 0 1rem; }
.qbadge { display:inline-block; padding: .32rem .78rem; border-radius: 999px; font-size: .78rem; font-weight: 600; letter-spacing: .02em; color:#a5f3fc; background: rgba(34,211,238,.1); border: 1px solid rgba(34,211,238,.3); margin: .25rem .4rem .1rem 0; }
.page-head { margin: .2rem 0 1.5rem; padding-bottom: 1.1rem; border-bottom: 1px solid var(--line); }
.page-head h2 { font-size: clamp(1.7rem, 3vw, 2.3rem); margin: 0 0 .4rem; color: #f8fafc; }
.page-head p { margin: 0; color: var(--muted); font-size: 1.02rem; max-width: 840px; line-height: 1.6; }
.section-title { display:flex; align-items:center; gap:.55rem; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size: .82rem; text-transform: uppercase; letter-spacing: .14em; color:#a5f3fc; margin: 1.35rem 0 .7rem; }
.section-title::before { content:""; width: 18px; height: 3px; border-radius: 3px; background: linear-gradient(90deg, var(--cyan), var(--violet)); display:inline-block; }
.qmetric { position:relative; overflow:hidden; background: linear-gradient(180deg, rgba(23,31,60,.92), rgba(14,21,44,.92)); border: 1px solid var(--line); border-radius: 1.1rem; padding: 1.05rem 1.2rem 1.05rem 1.35rem; box-shadow: 0 12px 30px rgba(2,6,23,.3); height: 100%; margin-bottom: .3rem; }
.qmetric::before { content:""; position:absolute; left:0; top:0; bottom:0; width: 4px; background: var(--accent, var(--cyan)); }
.qmetric-cyan { --accent: var(--cyan); }
.qmetric-violet { --accent: var(--violet); }
.qmetric-gold { --accent: var(--gold); }
.qmetric-pink { --accent: var(--pink); }
.qmetric-green { --accent: var(--green); }
.qmetric-label { font-size: .74rem; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); }
.qmetric-value { font-family:'Space Grotesk',sans-serif; font-weight: 700; font-size: clamp(1.5rem, 2.6vw, 2.05rem); line-height: 1.2; margin: .2rem 0 .1rem; color: #f8fafc; }
.qmetric-help { font-size: .86rem; color: var(--muted); }
.qcallout { border: 1px solid var(--line); border-left: 3px solid var(--accent, var(--cyan)); border-radius: .95rem; padding: 1rem 1.15rem; background: rgba(18,26,51,.65); margin: .9rem 0; }
.qcallout-cyan { --accent: var(--cyan); }
.qcallout-violet { --accent: var(--violet); }
.qcallout-pink { --accent: var(--pink); }
.qcallout-gold { --accent: var(--gold); }
.qcallout-green { --accent: var(--green); }
.qcallout h4 { margin: 0 0 .35rem; font-size: 1rem; color: #f8fafc; font-family:'Space Grotesk',sans-serif; }
.qcallout p { margin: 0; color: #cbd5e1; line-height: 1.62; font-size: .95rem; }
.qcard { background: linear-gradient(180deg, rgba(23,31,60,.9), rgba(14,21,44,.9)); border: 1px solid var(--line); border-radius: 1.15rem; padding: 1.25rem 1.3rem; height: 100%; box-shadow: 0 12px 30px rgba(2,6,23,.28); }
.qcard h3 { margin: 0 0 .45rem; font-size: 1.1rem; color: #f8fafc; }
.qcard p { margin: 0; color: #b6c2d9; line-height: 1.6; font-size: .93rem; }
.feature-card { margin-bottom: 1rem; transition: transform .18s ease, border-color .18s ease; }
.feature-card:hover { transform: translateY(-3px); border-color: rgba(34,211,238,.4); }
.feature-icon { width: 46px; height: 46px; border-radius: .9rem; display:flex; align-items:center; justify-content:center; font-size: 1.4rem; background: linear-gradient(135deg, rgba(34,211,238,.16), rgba(167,139,250,.18)); border: 1px solid rgba(34,211,238,.25); margin-bottom: .8rem; }
.card-hint { margin-top: .7rem !important; font-size: .8rem !important; font-weight: 600; letter-spacing: .04em; color: #7dd3fc !important; }
.step-card { background: rgba(18,26,51,.72); border: 1px solid var(--line); border-radius: 1.05rem; padding: 1.1rem 1.15rem; height: 100%; margin-bottom: .4rem; }
.step-num { font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:.8rem; color:#06101f; background: linear-gradient(135deg, var(--cyan), var(--violet)); width: 30px; height: 30px; border-radius: 50%; display:flex; align-items:center; justify-content:center; margin-bottom:.65rem; }
.step-card h4 { margin: 0 0 .3rem; font-size: 1rem; color:#f8fafc; }
.step-card p { margin: 0; color:#b6c2d9; font-size:.9rem; line-height:1.55; }
.coin-card { position: relative; overflow: hidden; border-radius: 1.3rem; padding: 1.6rem 1.2rem 1.3rem; background: radial-gradient(420px 240px at 50% 20%, rgba(129,140,248,.18), transparent 70%), linear-gradient(180deg, rgba(23,31,60,.95), rgba(12,18,38,.95)); border: 1px solid var(--line); text-align: center; }
.coin-stage { position: relative; height: 204px; display:flex; align-items:center; justify-content:center; perspective: 950px; }
.coin-glow { position:absolute; width: 170px; height: 170px; border-radius: 50%; filter: blur(42px); opacity: .55; }
.coin-glow-heads { background: rgba(251,191,36,.65); }
.coin-glow-tails { background: rgba(167,139,250,.7); }
.coin-3d { position: relative; width: 156px; height: 156px; transform-style: preserve-3d; }
.coin-face { position:absolute; inset:0; border-radius:50%; display:flex; flex-direction:column; align-items:center; justify-content:center; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size: 3.1rem; line-height:1; backface-visibility: hidden; -webkit-backface-visibility: hidden; }
.coin-face span { font-size: .68rem; letter-spacing: .2em; margin-top: .35rem; font-weight: 700; }
.coin-heads { background: radial-gradient(circle at 32% 26%, #fef3c7 0%, #fbbf24 45%, #d97706 100%); color:#3b2404; border: 4px solid #fde68a; box-shadow: inset 0 0 0 7px rgba(255,255,255,.2), 0 0 46px rgba(251,191,36,.55); }
.coin-tails { transform: rotateX(180deg); background: radial-gradient(circle at 32% 26%, #ede9fe 0%, #a78bfa 45%, #6d28d9 100%); color:#1e1042; border: 4px solid #ddd6fe; box-shadow: inset 0 0 0 7px rgba(255,255,255,.16), 0 0 46px rgba(167,139,250,.55); }
.coin-outcome { font-family:'Space Grotesk',sans-serif; font-weight:700; font-size: 2rem; letter-spacing: .05em; margin-top: 1rem; animation: coin-reveal .35s ease-out 1.05s both; }
.coin-outcome-heads { color: #fcd34d; }
.coin-outcome-tails { color: #c4b5fd; }
.coin-bit { display:inline-block; vertical-align: middle; margin-left: .55rem; padding: .14rem .65rem; border-radius: .65rem; font-size: 1rem; letter-spacing: .02em; color: var(--text); background: rgba(148,163,184,.14); border: 1px solid var(--line-strong); }
.coin-caption { margin-top: .55rem; color: var(--muted); font-size: .84rem; }
@keyframes coin-reveal { from { opacity: 0; transform: translateY(8px) scale(.96); } to { opacity: 1; transform: none; } }
.coin-idle { border-radius: 1.3rem; border: 1px dashed var(--line-strong); background: rgba(18,26,51,.5); padding: 2.4rem 1.2rem; text-align:center; color: var(--muted); }
.coin-idle-icon { font-size: 2.6rem; display:block; margin-bottom: .6rem; }
.dice-hero { display:flex; align-items:center; gap: 1.2rem; border-radius: 1.3rem; padding: 1.25rem 1.5rem; background: radial-gradient(360px 200px at 15% 30%, rgba(34,211,238,.16), transparent 70%), linear-gradient(180deg, rgba(23,31,60,.95), rgba(12,18,38,.95)); border: 1px solid var(--line); margin-bottom: .3rem; }
.die-big { flex: 0 0 auto; width: 96px; height: 96px; border-radius: 1.2rem; display:flex; align-items:center; justify-content:center; font-size: 4.6rem; line-height: 1; color:#06101f; background: linear-gradient(145deg, #a5f3fc, #22d3ee 55%, #818cf8); box-shadow: 0 14px 34px rgba(34,211,238,.28), inset 0 0 0 4px rgba(255,255,255,.28); }
.dice-hero-value { font-family:'Space Grotesk',sans-serif; font-weight:700; font-size: 1.9rem; color:#f8fafc; line-height: 1.15; }
.spot-label { font-size: .74rem; font-weight:700; letter-spacing:.12em; text-transform: uppercase; color: var(--muted); }
.spot-note { font-size: .86rem; color: var(--muted); margin-top: .2rem; }
.dice-strip { display:flex; flex-wrap: wrap; gap: .45rem; margin: .8rem 0 .2rem; }
.die-chip { display:inline-flex; align-items:center; gap:.3rem; padding: .28rem .6rem; border-radius: .7rem; background: rgba(34,211,238,.1); border: 1px solid rgba(34,211,238,.28); color:#e0f2fe; font-size: 1.05rem; line-height: 1; }
.die-chip b { font-size: .8rem; font-family:'Space Grotesk',sans-serif; color:#a5f3fc; }
.number-spotlight { border-radius: 1.3rem; padding: 1.3rem 1.5rem; background: radial-gradient(360px 200px at 15% 30%, rgba(167,139,250,.18), transparent 70%), linear-gradient(180deg, rgba(23,31,60,.95), rgba(12,18,38,.95)); border: 1px solid var(--line); display:flex; flex-direction: column; align-items:flex-start; gap: .15rem; height: 100%; }
.spot-bits { font-family:'Space Grotesk', monospace; font-weight:700; font-size: clamp(1.35rem, 2.6vw, 2rem); letter-spacing: .08em; color:#a5f3fc; word-break: break-all; line-height:1.25; }
.spot-decimal { font-family:'Space Grotesk', sans-serif; font-weight:700; font-size: clamp(1.8rem, 3vw, 2.5rem); color:#f8fafc; line-height:1.15; }
.spot-bits sub, .spot-decimal sub { font-size: .5em; color: var(--muted); font-weight: 600; margin-left: .15rem; }
.spot-arrow { color: var(--muted); font-size: 1.1rem; line-height: 1; margin: .25rem 0; }
.empty-state { border: 1px dashed var(--line-strong); border-radius: 1.1rem; padding: 1.8rem 1.4rem; text-align:center; color: var(--muted); background: rgba(18,26,51,.45); margin-top: 1rem; }
.empty-state b { color: var(--text); display:block; font-family:'Space Grotesk',sans-serif; font-size: 1.05rem; margin-bottom: .25rem; }
.concept-card { margin-bottom: 1rem; }
.concept-icon { width: 42px; height: 42px; border-radius: .8rem; display:flex; align-items:center; justify-content:center; font-size: 1.3rem; background: linear-gradient(135deg, rgba(34,211,238,.15), rgba(167,139,250,.18)); border: 1px solid rgba(34,211,238,.24); margin-bottom: .65rem; }
.concept-short { color:#e2e8f0 !important; font-weight:600; margin-bottom:.45rem !important; }
.concept-formula { margin-top: .75rem; padding: .55rem .75rem; border-radius: .65rem; background: rgba(11,16,32,.75); border: 1px solid var(--line); color:#a5f3fc; font-family:'Space Grotesk', monospace; font-size: .88rem; }
.sidebar-brand { display:flex; align-items:center; gap:.75rem; padding: .2rem .1rem 1rem; border-bottom: 1px solid var(--line); margin-bottom: .9rem; }
.sidebar-logo { flex: 0 0 auto; width: 44px; height: 44px; border-radius: 50%; display:flex; align-items:center; justify-content:center; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size: 1.3rem; color:#3b2404; background: radial-gradient(circle at 30% 25%, #fef3c7, #f59e0b 55%, #b45309); border: 3px solid #fde68a; box-shadow: 0 0 20px rgba(251,191,36,.35); }
.sidebar-brand-title { font-family:'Space Grotesk',sans-serif; font-weight:700; font-size: 1.02rem; color:#f8fafc; line-height:1.15; }
.sidebar-brand-sub { font-size: .76rem; color: var(--muted); letter-spacing:.04em; margin-top: .15rem; }
.sidebar-footer { margin-top: 1.4rem; padding: .9rem 1rem; border-radius: .9rem; background: rgba(34,211,238,.07); border: 1px solid rgba(34,211,238,.2); color:#bae6fd; font-size: .8rem; line-height: 1.55; }
.sidebar-footer b { color:#e0f2fe; }
.sidebar-footer span { display:block; color: var(--muted); margin-top:.3rem; }
.soft-divider { height: 1px; background: linear-gradient(90deg, transparent, var(--line-strong), transparent); margin: 1.6rem 0 .6rem; }
@media (max-width: 640px) { .hero { padding: 1.6rem 1.3rem; } .block-container { padding-left: 1rem; padding-right: 1rem; } .coin-stage { height: 184px; } .die-big { width: 78px; height: 78px; font-size: 3.7rem; } }
</style>"""

# Unicode die faces for faces 1 to 6.
DIE_FACES = {1: "⚀", 2: "⚁", 3: "⚂", 4: "⚃", 5: "⚄", 6: "⚅"}


# ---------------------------------------------------------------------------
# Page structure
# ---------------------------------------------------------------------------
def hero_html(title: str, subtitle: str, lead: str = "", badges=()) -> str:
    """Large gradient header used on the overview page."""
    badge_html = "".join(f'<span class="qbadge">{escape(str(badge))}</span>' for badge in badges)
    lead_html = f'<p class="hero-lead">{escape(lead)}</p>' if lead else ""
    return (
        f'<div class="hero"><h1>{escape(title)}</h1>'
        f'<p class="hero-sub">{escape(subtitle)}</p>{lead_html}'
        f'<div class="hero-badges">{badge_html}</div></div>'
    )


def page_header_html(title: str, subtitle: str) -> str:
    """Header used at the top of each feature page."""
    return (
        f'<div class="page-head"><h2>{escape(title)}</h2>'
        f'<p>{escape(subtitle)}</p></div>'
    )


def section_title_html(text: str) -> str:
    """Small uppercase section label with an accent bar."""
    return f'<div class="section-title">{escape(text)}</div>'


def soft_divider_html() -> str:
    return '<div class="soft-divider"></div>'


# ---------------------------------------------------------------------------
# Cards, metrics and callouts
# ---------------------------------------------------------------------------
def metric_html(label: str, value: str, helper: str = "", accent: str = "cyan") -> str:
    """Metric card. ``accent`` is one of cyan, violet, gold, pink, green."""
    helper_html = f'<div class="qmetric-help">{escape(helper)}</div>' if helper else ""
    return (
        f'<div class="qmetric qmetric-{accent}"><div class="qmetric-label">{escape(label)}</div>'
        f'<div class="qmetric-value">{escape(str(value))}</div>{helper_html}</div>'
    )


def callout_html(title: str, body: str, accent: str = "cyan") -> str:
    """Boxed explanation with a coloured left border."""
    return (
        f'<div class="qcallout qcallout-{accent}"><h4>{escape(title)}</h4>'
        f'<p>{escape(body)}</p></div>'
    )


def empty_state_html(title: str, text: str) -> str:
    return f'<div class="empty-state"><b>{escape(title)}</b>{escape(text)}</div>'


def feature_card_html(icon: str, title: str, body: str, hint: str = "Open it from the sidebar →") -> str:
    return (
        f'<div class="qcard feature-card"><div class="feature-icon">{icon}</div>'
        f'<h3>{escape(title)}</h3><p>{escape(body)}</p>'
        f'<p class="card-hint">{escape(hint)}</p></div>'
    )


def step_card_html(number: int, title: str, text: str) -> str:
    """One numbered step card."""
    return (
        f'<div class="step-card"><div class="step-num">{int(number)}</div>'
        f'<h4>{escape(title)}</h4><p>{escape(text)}</p></div>'
    )


def step_cards_html(steps) -> str:
    """Row of numbered step cards. ``steps`` is a list of (title, text) pairs."""
    return "".join(
        step_card_html(index, title, text)
        for index, (title, text) in enumerate(steps, start=1)
    )


def concept_card_html(concept: dict) -> str:
    formula = concept.get("formula", "")
    formula_html = f'<div class="concept-formula">{escape(formula)}</div>' if formula else ""
    return (
        f'<div class="qcard concept-card"><div class="concept-icon">{concept.get("icon", "◆")}</div>'
        f'<h3>{escape(concept["term"])}</h3>'
        f'<p class="concept-short">{escape(concept["short"])}</p>'
        f'<p>{escape(concept["detail"])}</p>{formula_html}</div>'
    )


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
def sidebar_brand_html() -> str:
    return (
        '<div class="sidebar-brand"><div class="sidebar-logo">Q</div>'
        '<div><div class="sidebar-brand-title">Quantum Coin Flip</div>'
        '<div class="sidebar-brand-sub">QRNG Lab · Qiskit + Aer</div></div></div>'
    )


def sidebar_footer_html() -> str:
    return (
        '<div class="sidebar-footer"><b>Ideal simulator</b>'
        '<span>All results come from the Qiskit Aer simulator on this computer. '
        'No real quantum hardware is used.</span></div>'
    )


# ---------------------------------------------------------------------------
# Feature visuals
# ---------------------------------------------------------------------------
def coin_idle_html() -> str:
    return (
        '<div class="coin-idle"><span class="coin-idle-icon">🪙</span>'
        'The coin is waiting in state |0⟩. Press the button to apply the H gate and measure.'
        '</div>'
    )


def coin_html(outcome: str, animation_key: int = 0) -> str:
    """Animated 3D coin that lands on HEADS (bit 0) or TAILS (bit 1).

    ``animation_key`` makes the keyframes unique, so the flip animation plays
    again on every new result.
    """
    if outcome not in ("HEADS", "TAILS"):
        raise ValueError("outcome must be HEADS or TAILS.")
    bit = "0" if outcome == "HEADS" else "1"
    spin = "heads" if outcome == "HEADS" else "tails"
    end_angle = "1800deg" if outcome == "HEADS" else "1980deg"
    animation = f"coin-spin-{spin}-{animation_key}"
    return (
        f'<div class="coin-card">'
        f'<style>@keyframes {animation}{{0%{{transform:rotateX(0deg) rotateY(0deg);}}'
        f'60%{{transform:rotateX({end_angle}) rotateY(10deg);}}'
        f'100%{{transform:rotateX({end_angle}) rotateY(0deg);}}}}</style>'
        f'<div class="coin-stage"><div class="coin-glow coin-glow-{spin}"></div>'
        f'<div class="coin-3d" style="animation:{animation} 1.3s cubic-bezier(.18,.72,.22,1) both;">'
        f'<div class="coin-face coin-heads">H<span>HEADS</span></div>'
        f'<div class="coin-face coin-tails">T<span>TAILS</span></div>'
        f'</div></div>'
        f'<div class="coin-outcome coin-outcome-{spin}">{outcome}'
        f'<span class="coin-bit">bit {bit}</span></div>'
        f'<div class="coin-caption">Measured on the Qiskit Aer Simulator · 1 shot</div>'
        f'</div>'
    )


def dice_hero_html(face: int) -> str:
    """Large highlight card for the latest dice roll."""
    if face not in DIE_FACES:
        raise ValueError("face must be a whole number from 1 to 6.")
    return (
        f'<div class="dice-hero"><div class="die-big">{DIE_FACES[face]}</div>'
        f'<div><div class="spot-label">Latest roll</div>'
        f'<div class="dice-hero-value">Face {face}</div>'
        f'<div class="spot-note">from one 3-qubit measurement</div></div></div>'
    )


def dice_strip_html(rolls) -> str:
    """Compact row of small die chips for a list of rolls."""
    if not rolls:
        return ""
    chips = "".join(
        f'<span class="die-chip">{DIE_FACES[roll]}<b>{roll}</b></span>' for roll in rolls
    )
    return f'<div class="dice-strip">{chips}</div>'


def number_spotlight_html(bits: str, decimal: int, num_qubits: int) -> str:
    """Highlight card that shows one bitstring and its decimal value."""
    return (
        f'<div class="number-spotlight"><div class="spot-label">First number from this run</div>'
        f'<div class="spot-bits">{escape(str(bits))}<sub>2</sub></div>'
        f'<div class="spot-arrow">↓ read as binary</div>'
        f'<div class="spot-decimal">{int(decimal):,}<sub>10</sub></div>'
        f'<div class="spot-note">{int(num_qubits)} qubit{"s" if int(num_qubits) != 1 else ""} measured once</div></div>'
    )
