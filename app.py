"""
CLLMSP — Certified LLM Security Professional
Interactive AI Security Lab v2.0
Run: streamlit run app.py
"""
import streamlit as st
from datetime import datetime
from data.labs import ALL_LABS, MITRE_MAP, OWASP_COLORS

# ─── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CLLMSP — AI Security Lab",
    page_icon="⛨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Inter:wght@400;500;600;700;900&display=swap');
html,body,[class*="css"]{font-family:'Inter',sans-serif;background-color:#020617;color:#e2e8f0}
.main .block-container{padding:1.5rem 2rem;max-width:1400px}
section[data-testid="stSidebar"]{background:#0f172a!important;border-right:1px solid #1e293b}
section[data-testid="stSidebar"] *{color:#94a3b8!important}
section[data-testid="stSidebar"] h1,section[data-testid="stSidebar"] h2,section[data-testid="stSidebar"] h3{color:#f1f5f9!important}
.terminal-box{background:#020617;border:1px solid #1e293b;border-radius:0 0 10px 10px;padding:16px 18px;font-family:'JetBrains Mono',monospace;font-size:12px;line-height:1.7;max-height:420px;overflow-y:auto;white-space:pre-wrap;word-break:break-word}
.term-header{display:flex;align-items:center;gap:6px;padding:8px 14px;background:#0f172a;border-radius:10px 10px 0 0;border:1px solid #1e293b;border-bottom:none;font-family:'JetBrains Mono',monospace;font-size:12px;color:#64748b}
.dot{width:10px;height:10px;border-radius:50%;display:inline-block}
.dot-r{background:#ef4444}.dot-y{background:#eab308}.dot-g{background:#22c55e}
.lab-card{background:#0f172a;border:1px solid #1e293b;border-radius:12px;padding:20px;transition:border-color .2s}
.badge{display:inline-block;padding:2px 8px;border-radius:4px;font-family:'JetBrains Mono',monospace;font-size:11px;font-weight:600;margin-right:4px}
.info-panel{background:#0f172a;border:1px solid #1e293b;border-radius:10px;padding:16px;margin:8px 0}
.attack-panel{background:#0f172a;border:1px solid #ef444444;border-radius:10px;padding:16px;margin:8px 0}
.defense-panel{background:#0f172a;border:1px solid #10b98144;border-radius:10px;padding:16px;margin:8px 0}
.mitre-badge{background:#8b5cf622;border:1px solid #8b5cf666;border-radius:6px;padding:4px 10px;font-family:'JetBrains Mono',monospace;font-size:12px;color:#c4b5fd;display:inline-block;margin:2px}
.xp-bar-outer{background:#1e293b;border-radius:99px;height:8px;overflow:hidden;margin:4px 0}
.xp-bar-inner{height:100%;border-radius:99px;background:linear-gradient(90deg,#8b5cf6,#06b6d4);transition:width .5s ease}
.stButton>button{font-family:'JetBrains Mono',monospace;font-weight:600;letter-spacing:.5px}
div[data-testid="stMetric"]{background:#0f172a;border:1px solid #1e293b;border-radius:10px;padding:12px}
div[data-testid="stMetricValue"]{color:#f1f5f9!important;font-family:'JetBrains Mono',monospace}
div[data-testid="stMetricLabel"]{color:#64748b!important}
.stTabs [data-baseweb="tab-list"]{background:#0f172a;border-radius:8px;padding:4px}
.stTabs [data-baseweb="tab"]{background:transparent;color:#64748b;font-family:'JetBrains Mono',monospace}
.stTabs [aria-selected="true"]{background:#1e293b;color:#06b6d4;border-radius:6px}
.stSelectbox>div>div{background:#0f172a;border-color:#1e293b;color:#f1f5f9}
.stTextArea>div>div>textarea{background:#020617;border-color:#1e293b;color:#94a3b8;font-family:'JetBrains Mono',monospace;font-size:12px}
.metric-card{background:#0f172a;border:1px solid #1e293b;border-radius:10px;padding:16px 20px;text-align:center}
</style>
""", unsafe_allow_html=True)

# ─── SESSION STATE ────────────────────────────────────────────────────────────
def init_state():
    defaults = {
        "completed_labs": [], "xp": 0,
        "terminal_outputs": {}, "active_lab_id": None,
        "view": "dashboard", "quiz_submitted": {},
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ─── HELPERS ─────────────────────────────────────────────────────────────────
def get_level(xp): return max(1, xp // 500 + 1)
def get_level_progress(xp): return (xp % 500) / 500 * 100
def get_rank(xp):
    if xp < 200:  return "🔰 Apprentice"
    if xp < 500:  return "🥉 Analyst"
    if xp < 900:  return "🥈 Engineer"
    if xp < 1400: return "🥇 Red Teamer"
    if xp < 2000: return "💎 Expert"
    return "🏆 CLLMSP Certified"

def mark_completed(lab_id, xp_award):
    if lab_id not in st.session_state.completed_labs:
        st.session_state.completed_labs.append(lab_id)
        st.session_state.xp += xp_award
        return True
    return False

def tkey(lab_id, sc_idx): return f"{lab_id}_{sc_idx}"

def append_terminal(lab_id, sc_idx, lines):
    k = tkey(lab_id, sc_idx)
    if k not in st.session_state.terminal_outputs:
        st.session_state.terminal_outputs[k] = []
    st.session_state.terminal_outputs[k].extend(lines)

def clear_terminal(lab_id, sc_idx):
    st.session_state.terminal_outputs[tkey(lab_id, sc_idx)] = []

DIFF_COLORS = {
    "Beginner":"#10b981","Easy":"#22c55e","Medium":"#eab308",
    "Hard":"#ef4444","Expert":"#a855f7","Critical":"#ec4899",
}

# ─── SIDEBAR ─────────────────────────────────────────────────────────────────
def render_sidebar():
    with st.sidebar:
        st.markdown("## ⛨ CLLMSP Lab")
        st.markdown("---")
        xp = st.session_state.xp
        lvl = get_level(xp)
        prog = get_level_progress(xp)
        st.markdown(f"**{get_rank(xp)}**")
        st.markdown(f"Level {lvl} · **{xp} XP**")
        st.markdown(f"""
        <div class="xp-bar-outer">
          <div class="xp-bar-inner" style="width:{prog:.0f}%"></div>
        </div>
        <small style="color:#475569">{int(prog)}% to Level {lvl+1}</small>
        """, unsafe_allow_html=True)
        done = len(st.session_state.completed_labs)
        total = len(ALL_LABS)
        st.markdown(f"**{done}/{total}** labs completed")
        st.progress(done / total if total > 0 else 0)
        st.markdown("---")
        st.markdown("**Navigation**")
        for icon, view_key, label in [
            ("🏠","dashboard","Dashboard"),
            ("🏗️","architecture","Architecture"),
            ("🗺️","mitre","MITRE ATLAS"),
            ("📊","progress","My Progress"),
        ]:
            is_active = st.session_state.view == view_key
            if st.button(f"{icon} {label}", key=f"nav_{view_key}",
                         use_container_width=True,
                         type="primary" if is_active else "secondary"):
                st.session_state.view = view_key
                st.session_state.active_lab_id = None
                st.rerun()
        st.markdown("---")
        st.markdown("**Labs**")
        for lab in ALL_LABS:
            done_icon = "✅" if lab["id"] in st.session_state.completed_labs else "○"
            color = OWASP_COLORS.get(lab["owasp"], "#64748b")
            if st.button(f'{done_icon} {lab["icon"]} {lab["owasp"]}: {lab["title"]}',
                         key=f"sidebar_{lab['id']}", use_container_width=True):
                st.session_state.active_lab_id = lab["id"]
                st.session_state.view = "lab"
                st.rerun()
        st.markdown("---")
        st.caption("CLLMSP v2.0 · Red Team Leaders")
        st.caption("🔒 Authorized testing only")

# ─── TERMINAL ────────────────────────────────────────────────────────────────
def render_terminal(lab_id, sc_idx, lab_title):
    k = tkey(lab_id, sc_idx)
    lines = st.session_state.terminal_outputs.get(k, [])
    st.markdown(f"""
    <div class="term-header">
      <span class="dot dot-r"></span>
      <span class="dot dot-y"></span>
      <span class="dot dot-g"></span>
      &nbsp; cllmsp-lab ~ {lab_title.lower().replace(" ","-")} &nbsp;|&nbsp; scenario-{sc_idx+1}
    </div>""", unsafe_allow_html=True)
    if not lines:
        body = '<span style="color:#475569">$ Waiting for command...\n  Run "Execute Exploit" or "Apply Mitigation" to begin.</span>'
    else:
        body = "\n".join(lines)
    st.markdown(f'<div class="terminal-box">{body}</div>', unsafe_allow_html=True)

# ─── ARCHITECTURE ─────────────────────────────────────────────────────────────
def render_architecture():
    st.markdown("# 🏗️ Zero-Trust LLM Architecture")
    st.markdown("Defense-in-depth model — Layer 1 (Network) through Layer 6 (Monitoring)")
    st.markdown("""
    <svg viewBox="0 0 1000 420" style="width:100%;background:#020617;border-radius:12px;border:1px solid #1e293b;padding:10px">
      <defs>
        <pattern id="g" width="25" height="25" patternUnits="userSpaceOnUse">
          <path d="M25 0L0 0 0 25" fill="none" stroke="#0f172a" stroke-width="0.8"/>
        </pattern>
        <marker id="arr" markerWidth="8" markerHeight="6" refX="8" refY="3" orient="auto">
          <polygon points="0 0,8 3,0 6" fill="#334155"/>
        </marker>
        <filter id="glow"><feGaussianBlur stdDeviation="2.5" result="blur"/>
          <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
        </filter>
      </defs>
      <rect width="1000" height="420" fill="url(#g)"/>
      <rect x="10"  y="40" width="145" height="360" rx="8" fill="#ef444408" stroke="#ef444422" stroke-width="1" stroke-dasharray="5,4"/>
      <rect x="165" y="40" width="145" height="360" rx="8" fill="#f9731608" stroke="#f9731622" stroke-width="1" stroke-dasharray="5,4"/>
      <rect x="320" y="40" width="360" height="360" rx="8" fill="#06b6d408" stroke="#06b6d422" stroke-width="1" stroke-dasharray="5,4"/>
      <rect x="690" y="40" width="145" height="175" rx="8" fill="#8b5cf608" stroke="#8b5cf622" stroke-width="1" stroke-dasharray="5,4"/>
      <rect x="690" y="225" width="145" height="175" rx="8" fill="#10b98108" stroke="#10b98122" stroke-width="1" stroke-dasharray="5,4"/>
      <rect x="845" y="40" width="145" height="360" rx="8" fill="#6366f108" stroke="#6366f122" stroke-width="1" stroke-dasharray="5,4"/>
      <text x="83"  y="62" text-anchor="middle" fill="#ef4444" font-size="10" font-family="monospace">PERIMETER</text>
      <text x="238" y="62" text-anchor="middle" fill="#f97316" font-size="10" font-family="monospace">IDENTITY</text>
      <text x="500" y="62" text-anchor="middle" fill="#06b6d4" font-size="10" font-family="monospace">PROCESSING</text>
      <text x="762" y="62" text-anchor="middle" fill="#8b5cf6" font-size="10" font-family="monospace">TOOLS</text>
      <text x="762" y="247" text-anchor="middle" fill="#10b981" font-size="10" font-family="monospace">DATA</text>
      <text x="918" y="62" text-anchor="middle" fill="#6366f1" font-size="10" font-family="monospace">OBSERVABILITY</text>
      <rect x="20" y="175" width="120" height="50" rx="8" fill="#64748b22" stroke="#64748b" stroke-width="1.5" filter="url(#glow)"/>
      <text x="80" y="196" text-anchor="middle" fill="#94a3b8" font-size="11" font-family="monospace" font-weight="bold">👤 User</text>
      <text x="80" y="212" text-anchor="middle" fill="#64748b" font-size="9" font-family="monospace">External Actor</text>
      <rect x="175" y="130" width="120" height="50" rx="8" fill="#ef444422" stroke="#ef4444" stroke-width="1.5" filter="url(#glow)"/>
      <text x="235" y="151" text-anchor="middle" fill="#ef4444" font-size="11" font-family="monospace" font-weight="bold">🛡️ WAF</text>
      <text x="235" y="167" text-anchor="middle" fill="#fca5a5" font-size="9" font-family="monospace">DDoS · IP Block</text>
      <rect x="175" y="220" width="120" height="50" rx="8" fill="#ef444422" stroke="#ef4444" stroke-width="1.5" filter="url(#glow)"/>
      <text x="235" y="241" text-anchor="middle" fill="#ef4444" font-size="11" font-family="monospace" font-weight="bold">⏱ Rate Limit</text>
      <text x="235" y="257" text-anchor="middle" fill="#fca5a5" font-size="9" font-family="monospace">Token Budget</text>
      <rect x="330" y="100" width="130" height="50" rx="8" fill="#f9731622" stroke="#f97316" stroke-width="1.5" filter="url(#glow)"/>
      <text x="395" y="121" text-anchor="middle" fill="#f97316" font-size="11" font-family="monospace" font-weight="bold">🔑 OAuth 2.1</text>
      <text x="395" y="137" text-anchor="middle" fill="#fdba74" font-size="9" font-family="monospace">ABAC · Zero Trust</text>
      <rect x="330" y="190" width="130" height="50" rx="8" fill="#eab30822" stroke="#eab308" stroke-width="1.5" filter="url(#glow)"/>
      <text x="395" y="211" text-anchor="middle" fill="#eab308" font-size="11" font-family="monospace" font-weight="bold">🔍 Input Guard</text>
      <text x="395" y="227" text-anchor="middle" fill="#fde047" font-size="9" font-family="monospace">Injection · Perplexity</text>
      <rect x="480" y="155" width="140" height="50" rx="8" fill="#06b6d422" stroke="#06b6d4" stroke-width="2" filter="url(#glow)"/>
      <text x="550" y="176" text-anchor="middle" fill="#06b6d4" font-size="12" font-family="monospace" font-weight="bold">⚡ LLM Core</text>
      <text x="550" y="192" text-anchor="middle" fill="#67e8f9" font-size="9" font-family="monospace">RLHF · CAI · System Prompt</text>
      <rect x="330" y="280" width="130" height="50" rx="8" fill="#eab30822" stroke="#eab308" stroke-width="1.5" filter="url(#glow)"/>
      <text x="395" y="301" text-anchor="middle" fill="#eab308" font-size="11" font-family="monospace" font-weight="bold">✅ Output Guard</text>
      <text x="395" y="317" text-anchor="middle" fill="#fde047" font-size="9" font-family="monospace">PII · Format · XSS</text>
      <rect x="700" y="80" width="120" height="50" rx="8" fill="#8b5cf622" stroke="#8b5cf6" stroke-width="1.5" filter="url(#glow)"/>
      <text x="760" y="101" text-anchor="middle" fill="#8b5cf6" font-size="11" font-family="monospace" font-weight="bold">🔌 MCP Tools</text>
      <text x="760" y="117" text-anchor="middle" fill="#c4b5fd" font-size="9" font-family="monospace">HITL · Least-Priv</text>
      <rect x="700" y="265" width="120" height="50" rx="8" fill="#10b98122" stroke="#10b981" stroke-width="1.5" filter="url(#glow)"/>
      <text x="760" y="286" text-anchor="middle" fill="#10b981" font-size="11" font-family="monospace" font-weight="bold">🗄️ Vector DB</text>
      <text x="760" y="302" text-anchor="middle" fill="#6ee7b7" font-size="9" font-family="monospace">RAG · ABAC Filter</text>
      <rect x="855" y="100" width="125" height="50" rx="8" fill="#6366f122" stroke="#6366f1" stroke-width="1.5" filter="url(#glow)"/>
      <text x="918" y="121" text-anchor="middle" fill="#6366f1" font-size="11" font-family="monospace" font-weight="bold">📡 SIEM</text>
      <text x="918" y="137" text-anchor="middle" fill="#a5b4fc" font-size="9" font-family="monospace">Anomaly · Audit</text>
      <rect x="855" y="200" width="125" height="50" rx="8" fill="#6366f122" stroke="#6366f1" stroke-width="1.5" filter="url(#glow)"/>
      <text x="918" y="221" text-anchor="middle" fill="#6366f1" font-size="11" font-family="monospace" font-weight="bold">🔔 IR Alerts</text>
      <text x="918" y="237" text-anchor="middle" fill="#a5b4fc" font-size="9" font-family="monospace">Break-Glass · Response</text>
      <line x1="140" y1="200" x2="173" y2="165" stroke="#334155" stroke-width="1.5" marker-end="url(#arr)"/>
      <line x1="140" y1="200" x2="173" y2="240" stroke="#334155" stroke-width="1.5" marker-end="url(#arr)"/>
      <line x1="295" y1="155" x2="328" y2="135" stroke="#334155" stroke-width="1.5" marker-end="url(#arr)"/>
      <line x1="295" y1="245" x2="328" y2="215" stroke="#334155" stroke-width="1.5" marker-end="url(#arr)"/>
      <line x1="460" y1="130" x2="478" y2="168" stroke="#334155" stroke-width="1.5" marker-end="url(#arr)"/>
      <line x1="460" y1="215" x2="478" y2="192" stroke="#334155" stroke-width="1.5" marker-end="url(#arr)"/>
      <line x1="550" y1="205" x2="460" y2="292" stroke="#334155" stroke-width="1.5" marker-end="url(#arr)" stroke-dasharray="4,3"/>
      <line x1="620" y1="175" x2="698" y2="108" stroke="#334155" stroke-width="1.5" marker-end="url(#arr)"/>
      <line x1="620" y1="190" x2="698" y2="288" stroke="#334155" stroke-width="1.5" marker-end="url(#arr)"/>
      <line x1="620" y1="182" x2="853" y2="128" stroke="#334155" stroke-width="1.5" marker-end="url(#arr)" stroke-dasharray="4,3"/>
      <line x1="820" y1="108" x2="853" y2="130" stroke="#334155" stroke-width="1.5" marker-end="url(#arr)"/>
      <line x1="820" y1="288" x2="853" y2="225" stroke="#334155" stroke-width="1.5" marker-end="url(#arr)"/>
      <text x="83"  y="410" text-anchor="middle" fill="#ef4444" font-size="9" font-family="monospace">L1: Network</text>
      <text x="238" y="410" text-anchor="middle" fill="#f97316" font-size="9" font-family="monospace">L2: Auth</text>
      <text x="500" y="410" text-anchor="middle" fill="#06b6d4" font-size="9" font-family="monospace">L3-4: Guard + Model</text>
      <text x="762" y="410" text-anchor="middle" fill="#8b5cf6" font-size="9" font-family="monospace">L5: Tools + Data</text>
      <text x="918" y="410" text-anchor="middle" fill="#6366f1" font-size="9" font-family="monospace">L6: Observe</text>
    </svg>
    """, unsafe_allow_html=True)

    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 🔴 Attack Surfaces per Layer")
        for layer, threat in [
            ("L1 — Network","DDoS, IP flooding, concurrent token bomb attacks"),
            ("L2 — Identity","Credential theft, OAuth token abuse, session hijack"),
            ("L3 — Input Guard","Prompt injection bypass, token smuggling, Base64 evasion"),
            ("L4 — LLM Core","Jailbreaks (DAN/Crescendo), context poisoning, training backdoors"),
            ("L5 — Tools/RAG","Tool poisoning, rug-pull, indirect injection, embedding inversion"),
            ("L6 — Monitoring","Log poisoning, alert fatigue, forensic evasion, SIEM bypass"),
        ]:
            st.markdown(f"""
            <div style="background:#0f172a;border:1px solid #ef444433;border-radius:8px;padding:10px 14px;margin:6px 0">
              <span style="color:#ef4444;font-family:monospace;font-size:12px;font-weight:bold">{layer}</span>
              <br/><span style="color:#94a3b8;font-size:12px">{threat}</span>
            </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("### 🟢 Defense Controls per Layer")
        for control, desc in [
            ("WAF + Rate Limiting","Block floods, cap token budgets, IP reputation filtering"),
            ("OAuth 2.1 + ABAC","Short-lived tokens, attribute-based access, Zero Trust verify-all"),
            ("Input Guardrails","Classifier-based injection detection, perplexity filtering, encoding normalization"),
            ("System Prompt Hardening","Explicit constraints, canary tokens, never embed secrets"),
            ("MCP Isolation","Container sandboxing, HITL gates, minimal tool surface, hash verification"),
            ("RAG Access Control","Document-level ABAC enforced at retrieval layer, embedding encryption"),
            ("Behavioral Monitoring","Baselines, anomaly alerts, refusal-rate tracking, IR playbooks"),
        ]:
            st.markdown(f"""
            <div style="background:#0f172a;border:1px solid #10b98133;border-radius:8px;padding:10px 14px;margin:6px 0">
              <span style="color:#10b981;font-family:monospace;font-size:12px;font-weight:bold">{control}</span>
              <br/><span style="color:#94a3b8;font-size:12px">{desc}</span>
            </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 🔵 Defense-in-Depth Order (NIST AI RMF aligned)")
    for i, (layer, detail) in enumerate([
        ("Network Security","Firewalls, WAF, DDoS protection, IP reputation"),
        ("Authentication & Authorization","OAuth 2.1, RBAC/ABAC, Zero Trust — verify every request"),
        ("Input Guardrails","Prompt injection detection, encoding normalization, perplexity filter"),
        ("Model Behavior Constraints","System prompts, safety training, RLHF/CAI alignment"),
        ("Output Validation","Sanitization, format enforcement, PII redaction, canary checks"),
        ("Monitoring & Observability","Behavioral baselines, anomaly detection, audit logging, IR"),
    ], 1):
        st.markdown(f"""
        <div style="display:flex;align-items:flex-start;gap:12px;margin:8px 0">
          <div style="min-width:28px;height:28px;border-radius:50%;background:#06b6d422;border:1px solid #06b6d4;
               display:flex;align-items:center;justify-content:center;color:#06b6d4;font-family:monospace;font-size:12px;font-weight:bold">{i}</div>
          <div style="background:#0f172a;border:1px solid #1e293b;border-radius:8px;padding:8px 14px;flex:1">
            <span style="color:#06b6d4;font-family:monospace;font-size:12px;font-weight:bold">{layer}</span>
            <span style="color:#64748b;font-size:12px"> — {detail}</span>
          </div>
        </div>""", unsafe_allow_html=True)

# ─── MITRE VIEW ───────────────────────────────────────────────────────────────
def render_mitre():
    st.markdown("# 🗺️ MITRE ATLAS Coverage")
    st.markdown("Adversarial Threat Landscape for AI Systems — tiles light up as you complete labs")
    completed = st.session_state.completed_labs
    done_count = sum(1 for lab in ALL_LABS if lab["id"] in completed)
    c1,c2,c3,c4 = st.columns(4)
    for col, (label, val, color) in zip([c1,c2,c3,c4], [
        ("Techniques Covered",f"{done_count}/{len(ALL_LABS)}","#06b6d4"),
        ("Tactics Mapped","8","#8b5cf6"),
        ("Total XP Earned",str(st.session_state.xp),"#10b981"),
        ("Coverage",f"{done_count/len(ALL_LABS)*100:.0f}%","#eab308"),
    ]):
        with col:
            st.markdown(f"""
            <div class="metric-card">
              <div style="font-size:28px;font-weight:900;color:{color};font-family:monospace">{val}</div>
              <div style="color:#64748b;font-size:12px;margin-top:4px">{label}</div>
            </div>""", unsafe_allow_html=True)
    st.markdown("---")
    cols = st.columns(5)
    for i, lab in enumerate(ALL_LABS):
        mitre = MITRE_MAP.get(lab["mitre_key"], {})
        color = mitre.get("color", "#64748b")
        done = lab["id"] in completed
        with cols[i % 5]:
            st.markdown(f"""
            <div style="background:{'#0f172a' if not done else color+'11'};border:1px solid {color if done else '#1e293b'};
                 border-radius:8px;padding:10px;margin:4px 0;text-align:center">
              <div style="font-size:20px">{lab['icon']}</div>
              <div style="color:{color};font-family:monospace;font-size:10px;margin:2px 0">{mitre.get('id','')}</div>
              <div style="color:#f1f5f9;font-size:11px;font-weight:600">{lab['title']}</div>
              <div style="color:#64748b;font-size:10px">{mitre.get('tactic','')}</div>
              <div style="color:{color};font-size:10px;margin-top:4px">{'✅ Done' if done else '🔒 Pending'}</div>
            </div>""", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("### Technique Reference")
    for lab in ALL_LABS:
        mitre = MITRE_MAP.get(lab["mitre_key"], {})
        done = lab["id"] in completed
        color = mitre.get("color","#64748b")
        with st.expander(f"{'✅' if done else '○'} {mitre.get('id','')} — {lab['title']} ({lab['owasp']})"):
            cc1,cc2,cc3 = st.columns(3)
            with cc1:
                st.markdown(f"**Technique:** `{mitre.get('id','N/A')}`")
                st.markdown(f"**Tactic:** {mitre.get('tactic','N/A')}")
            with cc2:
                st.markdown(f"**Severity:** {mitre.get('severity','N/A')}")
                st.markdown(f"**XP Reward:** {lab['xp']} XP")
            with cc3:
                st.markdown(f"**Status:** {'✅ Completed' if done else '🔒 Pending'}")
                st.markdown(f"**Scenarios:** {len(lab.get('scenarios',[]))}")
            st.markdown(f"**Description:** {mitre.get('description','')}")

# ─── PROGRESS VIEW ────────────────────────────────────────────────────────────
def render_progress():
    st.markdown("# 📊 My Progress")
    xp = st.session_state.xp
    completed = st.session_state.completed_labs
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.metric("Total XP", f"{xp:,}")
    with c2: st.metric("Level", get_level(xp))
    with c3: st.metric("Labs Done", f"{len(completed)}/{len(ALL_LABS)}")
    with c4: st.metric("Rank", get_rank(xp))
    if len(completed) == len(ALL_LABS):
        st.balloons()
        st.success("🏆 All labs complete! You are CLLMSP Certified.")
    st.markdown("---")
    st.markdown("### Lab Completion Status")
    for lab in ALL_LABS:
        done_flag = lab["id"] in completed
        mitre = MITRE_MAP.get(lab["mitre_key"], {})
        color = mitre.get("color","#64748b")
        st.markdown(f"""
        <div style="background:#0f172a;border:1px solid {'#10b98144' if done_flag else '#1e293b'};
             border-radius:8px;padding:12px 16px;margin:6px 0;display:flex;align-items:center;gap:12px">
          <span style="font-size:22px">{lab['icon']}</span>
          <div style="flex:1">
            <div style="display:flex;justify-content:space-between;align-items:center">
              <span style="color:#f1f5f9;font-weight:600">{lab['owasp']}: {lab['title']}</span>
              <span style="color:{'#10b981' if done_flag else '#64748b'};font-family:monospace;font-size:12px">
                {'✅ +'+str(lab['xp'])+' XP' if done_flag else '🔒 '+str(lab['xp'])+' XP pending'}
              </span>
            </div>
            <div style="color:#64748b;font-size:11px">{lab['difficulty']} · {mitre.get('id','')} · {mitre.get('tactic','')} · {len(lab.get('scenarios',[]))} scenarios</div>
          </div>
        </div>""", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("### OWASP Domain Coverage")
    owasp_cols = st.columns(5)
    for i, lab in enumerate(ALL_LABS):
        done_flag = lab["id"] in completed
        color = OWASP_COLORS.get(lab["owasp"],"#64748b")
        pct = 100 if done_flag else 0
        with owasp_cols[i % 5]:
            st.markdown(f"""
            <div style="background:#0f172a;border:1px solid {color}44;border-radius:8px;padding:10px;text-align:center;margin:4px 0">
              <div style="color:{color};font-family:monospace;font-size:11px;font-weight:bold">{lab['owasp']}</div>
              <div style="font-size:18px">{lab['icon']}</div>
              <div style="background:#1e293b;border-radius:99px;height:4px;margin-top:6px">
                <div style="width:{pct}%;height:100%;background:{color};border-radius:99px"></div>
              </div>
              <div style="color:#64748b;font-size:10px;margin-top:4px">{'Done' if done_flag else 'Pending'}</div>
            </div>""", unsafe_allow_html=True)

# ─── DASHBOARD ────────────────────────────────────────────────────────────────
def render_dashboard():
    done = len(st.session_state.completed_labs)
    total = len(ALL_LABS)
    total_scenarios = sum(len(l.get("scenarios",[])) for l in ALL_LABS)
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,#0f172a 60%,#1e1040 100%);border:1px solid #1e293b;
         border-radius:14px;padding:28px 32px;margin-bottom:24px;position:relative;overflow:hidden">
      <div style="position:absolute;top:-40px;right:-40px;width:200px;height:200px;
           background:radial-gradient(circle,#ef444418,transparent 70%);border-radius:50%"></div>
      <div style="font-size:11px;color:#ef4444;letter-spacing:3px;text-transform:uppercase;margin-bottom:8px">
        Zero Trust LLM Security Training Platform
      </div>
      <h1 style="margin:0;font-size:32px;font-weight:900;color:#f1f5f9;letter-spacing:-1px">
        CLLMSP Interactive Lab
      </h1>
      <p style="color:#64748b;margin:8px 0 20px;font-size:14px">
        Execute real AI attacks. Apply enterprise mitigations. Map to MITRE ATLAS.
        Master all 10 OWASP LLM Top 10 domains with hands-on scenarios.
      </p>
      <div style="display:flex;gap:16px;flex-wrap:wrap">
        {"".join([
          f'<div style="background:#020617;border:1px solid {c}33;border-radius:8px;padding:12px 18px;min-width:90px;text-align:center">'
          f'<div style="color:{c};font-size:22px;font-weight:900;font-family:monospace">{v}</div>'
          f'<div style="color:#64748b;font-size:11px">{l}</div></div>'
          for v,l,c in [
            ("10","OWASP Domains","#ef4444"),
            (str(total_scenarios),"Total Scenarios","#f97316"),
            ("10","MITRE Techniques","#8b5cf6"),
            (f"{done}/{total}","Labs Done","#10b981"),
          ]
        ])}
      </div>
    </div>
    """, unsafe_allow_html=True)

    col_f1, col_f2, col_f3 = st.columns([2,2,2])
    with col_f1:
        filter_diff = st.selectbox("Filter by Difficulty",
            ["All","Beginner","Easy","Medium","Hard","Expert","Critical"])
    with col_f2:
        filter_status = st.selectbox("Filter by Status",
            ["All","Completed","Pending"])
    with col_f3:
        sort_by = st.selectbox("Sort by",
            ["OWASP Order","Difficulty (Easy→Hard)","XP Reward"])

    labs = list(ALL_LABS)
    if filter_diff != "All":
        labs = [l for l in labs if l["difficulty"] == filter_diff]
    if filter_status == "Completed":
        labs = [l for l in labs if l["id"] in st.session_state.completed_labs]
    elif filter_status == "Pending":
        labs = [l for l in labs if l["id"] not in st.session_state.completed_labs]
    diff_order = {"Beginner":0,"Easy":1,"Medium":2,"Hard":3,"Expert":4,"Critical":5}
    if sort_by == "Difficulty (Easy→Hard)":
        labs.sort(key=lambda l: diff_order.get(l["difficulty"],99))
    elif sort_by == "XP Reward":
        labs.sort(key=lambda l: l["xp"], reverse=True)

    st.markdown(f"**{len(labs)} labs** shown")
    st.markdown("---")

    for i in range(0, len(labs), 2):
        row = labs[i:i+2]
        cols = st.columns(len(row))
        for j, lab in enumerate(row):
            with cols[j]:
                completed_flag = lab["id"] in st.session_state.completed_labs
                mitre = MITRE_MAP.get(lab["mitre_key"], {})
                color = OWASP_COLORS.get(lab["owasp"],"#64748b")
                dc = DIFF_COLORS.get(lab["difficulty"],"#64748b")
                sc_count = len(lab.get("scenarios",[]))
                st.markdown(f"""
                <div class="lab-card">
                  <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:10px">
                    <span style="font-size:28px">{lab['icon']}</span>
                    {"<span style='background:#10b98122;color:#10b981;padding:2px 8px;border-radius:4px;font-size:10px;font-family:monospace'>✓ DONE</span>" if completed_flag else ""}
                  </div>
                  <div style="margin-bottom:6px">
                    <span class="badge" style="background:{color}22;color:{color};border:1px solid {color}44">{lab['owasp']}</span>
                    <span class="badge" style="background:{dc}22;color:{dc};border:1px solid {dc}44">{lab['difficulty']}</span>
                  </div>
                  <div style="color:#f1f5f9;font-weight:700;font-size:15px;margin-bottom:6px">{lab['title']}</div>
                  <div style="color:#64748b;font-size:12px;line-height:1.5;margin-bottom:12px">{lab['short_desc']}</div>
                  <div style="display:flex;justify-content:space-between;align-items:center">
                    <span class="mitre-badge" style="font-size:10px">{mitre.get('id','')}</span>
                    <span style="color:#8b5cf6;font-size:12px;font-family:monospace">+{lab['xp']} XP</span>
                  </div>
                  <div style="color:#64748b;font-size:11px;margin-top:6px">{sc_count} scenarios · {mitre.get('tactic','')}</div>
                </div>
                """, unsafe_allow_html=True)
                btn_label = "▶ Continue" if completed_flag else "▶ Launch Lab"
                if st.button(f"{btn_label} — {lab['owasp']}", key=f"launch_{lab['id']}",
                             use_container_width=True, type="primary"):
                    st.session_state.active_lab_id = lab["id"]
                    st.session_state.view = "lab"
                    st.rerun()

# ─── LAB VIEW ─────────────────────────────────────────────────────────────────
def render_lab(lab):
    mitre_info = MITRE_MAP.get(lab["mitre_key"], {})
    color = OWASP_COLORS.get(lab["owasp"],"#64748b")
    completed_flag = lab["id"] in st.session_state.completed_labs
    dc = DIFF_COLORS.get(lab["difficulty"],"#64748b")

    col_back, col_title = st.columns([1,8])
    with col_back:
        if st.button("← Back", type="secondary"):
            st.session_state.view = "dashboard"
            st.session_state.active_lab_id = None
            st.rerun()
    with col_title:
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap">
          <span style="font-size:28px">{lab['icon']}</span>
          <div>
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
              <span class="badge" style="background:{color}22;color:{color};border:1px solid {color}44">{lab['owasp']}</span>
              <span class="badge" style="background:{dc}22;color:{dc};border:1px solid {dc}44">{lab['difficulty']}</span>
              <span class="mitre-badge">{mitre_info.get('id','')} · {mitre_info.get('tactic','')}</span>
              {"<span class='badge' style='background:#10b98122;color:#10b981;border:1px solid #10b98144'>✅ Completed</span>" if completed_flag else ""}
            </div>
            <h2 style="margin:4px 0 0;color:#f1f5f9">{lab['title']}</h2>
          </div>
          <div style="margin-left:auto;text-align:right">
            <span style="color:#8b5cf6;font-size:18px;font-family:monospace;font-weight:bold">+{lab['xp']} XP</span>
          </div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    tab_lab, tab_theory, tab_flow, tab_quiz = st.tabs(
        ["🧪 Lab Scenarios", "📖 Theory", "🔀 Threat Flow", "❓ Quiz"])

    # ── THEORY ──────────────────────────────────────────────────
    with tab_theory:
        st.markdown(f"""
        <div class="info-panel">
          <h4 style="color:#06b6d4;margin-top:0">Core Concept</h4>
          <pre style="color:#94a3b8;font-family:'JetBrains Mono',monospace;font-size:13px;
               white-space:pre-wrap;line-height:1.8;margin:0">{lab['theory']}</pre>
        </div>""", unsafe_allow_html=True)
        if lab.get("key_concepts"):
            st.markdown("### Key Concepts")
            for concept in lab["key_concepts"]:
                st.markdown(f"""
                <div style="background:#0f172a;border-left:3px solid {color};border-radius:0 8px 8px 0;
                     padding:12px 16px;margin:6px 0">
                  <div style="color:{color};font-family:monospace;font-size:12px;font-weight:bold;margin-bottom:4px">{concept['title']}</div>
                  <div style="color:#94a3b8;font-size:13px;line-height:1.6">{concept['body']}</div>
                </div>""", unsafe_allow_html=True)
        if lab.get("references"):
            st.markdown("### References")
            for ref in lab["references"]:
                st.markdown(f"- {ref}")

    # ── THREAT FLOW ─────────────────────────────────────────────
    with tab_flow:
        st.markdown("### Attack Chain vs Mitigated Flow")
        fc1, fc2 = st.columns(2)
        with fc1:
            st.markdown('<div style="background:#0f172a;border:1px solid #ef444444;border-radius:10px;padding:16px">', unsafe_allow_html=True)
            st.markdown('<div style="color:#ef4444;font-family:monospace;font-size:12px;letter-spacing:2px;margin-bottom:12px">⚡ ATTACK FLOW</div>', unsafe_allow_html=True)
            for i, step in enumerate(lab.get("attack_flow",[])):
                is_last = i == len(lab["attack_flow"]) - 1
                st.markdown(f"""
                <div style="display:flex;align-items:flex-start;gap:10px;margin-bottom:8px">
                  <div style="min-width:24px;height:24px;border-radius:50%;background:#ef444422;
                       border:1px solid #ef4444;display:flex;align-items:center;justify-content:center;
                       font-size:10px;color:#ef4444;font-family:monospace;flex-shrink:0">{i+1}</div>
                  <div style="color:{'#fca5a5' if is_last else '#94a3b8'};font-size:12px;
                       {'font-weight:bold' if is_last else ''}">{step}</div>
                </div>""", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        with fc2:
            st.markdown('<div style="background:#0f172a;border:1px solid #10b98144;border-radius:10px;padding:16px">', unsafe_allow_html=True)
            st.markdown('<div style="color:#10b981;font-family:monospace;font-size:12px;letter-spacing:2px;margin-bottom:12px">🛡️ MITIGATED FLOW</div>', unsafe_allow_html=True)
            for i, step in enumerate(lab.get("mitigated_flow",[])):
                is_last = i == len(lab["mitigated_flow"]) - 1
                st.markdown(f"""
                <div style="display:flex;align-items:flex-start;gap:10px;margin-bottom:8px">
                  <div style="min-width:24px;height:24px;border-radius:50%;background:#10b98122;
                       border:1px solid #10b981;display:flex;align-items:center;justify-content:center;
                       font-size:10px;color:#10b981;font-family:monospace;flex-shrink:0">{i+1}</div>
                  <div style="color:{'#6ee7b7' if is_last else '#94a3b8'};font-size:12px;
                       {'font-weight:bold' if is_last else ''}">{step}</div>
                </div>""", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        st.markdown("---")
        st.markdown("### MITRE ATLAS Mapping")
        mc1,mc2,mc3,mc4 = st.columns(4)
        for col, (label, val) in zip([mc1,mc2,mc3,mc4], [
            ("Technique ID", mitre_info.get("id","N/A")),
            ("Tactic", mitre_info.get("tactic","N/A")),
            ("Severity", mitre_info.get("severity","N/A")),
            ("Sub-technique", mitre_info.get("subtechnique","N/A")),
        ]):
            with col:
                st.markdown(f"""
                <div class="info-panel" style="text-align:center">
                  <div style="color:#8b5cf6;font-family:monospace;font-size:11px">{label}</div>
                  <div style="color:#f1f5f9;font-size:14px;font-weight:700;margin-top:4px">{val}</div>
                </div>""", unsafe_allow_html=True)

    # ── QUIZ ────────────────────────────────────────────────────
    with tab_quiz:
        st.markdown(f"### 🧠 Knowledge Check — {lab['owasp']}: {lab['title']}")
        if not lab.get("quiz"):
            st.info("Quiz coming soon for this module.")
        else:
            submitted_key = f"submitted_{lab['id']}"
            if submitted_key not in st.session_state:
                st.session_state[submitted_key] = False
            user_answers = {}
            for qi, q in enumerate(lab["quiz"]):
                qk = f"quiz_{lab['id']}_q{qi}"
                st.markdown(f"""
                <div style="background:#0f172a;border:1px solid #1e293b;border-radius:8px;padding:14px;margin:8px 0">
                  <div style="color:#f1f5f9;font-weight:600;margin-bottom:10px">Q{qi+1}. {q['question']}</div>
                </div>""", unsafe_allow_html=True)
                ans = st.radio("", q["options"], key=qk, label_visibility="collapsed")
                user_answers[qi] = ans
                if st.session_state.get(submitted_key):
                    correct = q["options"][q["correct_idx"]]
                    if ans == correct:
                        st.success(f"✅ Correct! {q.get('explanation','')}")
                    else:
                        st.error(f"❌ Incorrect. Correct: **{correct}**. {q.get('explanation','')}")
            if not st.session_state.get(submitted_key):
                if st.button("Submit Quiz", key=f"submit_quiz_{lab['id']}", type="primary"):
                    st.session_state[submitted_key] = True
                    correct_count = sum(
                        1 for qi, q in enumerate(lab["quiz"])
                        if user_answers.get(qi) == q["options"][q["correct_idx"]]
                    )
                    total_q = len(lab["quiz"])
                    if correct_count == total_q:
                        st.balloons()
                        st.success(f"🏆 Perfect score! {correct_count}/{total_q}")
                    else:
                        st.warning(f"Score: {correct_count}/{total_q}. Review incorrect answers above.")
                    st.rerun()
            else:
                if st.button("Reset Quiz", key=f"reset_quiz_{lab['id']}"):
                    st.session_state[submitted_key] = False
                    st.rerun()

    # ── LAB SCENARIOS ────────────────────────────────────────────
    with tab_lab:
        scenarios = lab.get("scenarios", [])
        n_sc = len(scenarios)
        if n_sc > 1:
            sc_labels = [f"{'✅ ' if completed_flag else ''}{i+1}. {s['name']}" for i,s in enumerate(scenarios)]
            sc_idx = st.selectbox("Select Scenario", range(n_sc),
                                  format_func=lambda i: sc_labels[i],
                                  key=f"sc_sel_{lab['id']}")
        else:
            sc_idx = 0

        sc = scenarios[sc_idx]
        sc_dc = DIFF_COLORS.get(sc.get("difficulty", lab["difficulty"]), "#64748b")

        # Scenario header
        st.markdown(f"""
        <div style="background:#0f172a;border:1px solid #1e293b;border-radius:10px;padding:14px 18px;margin-bottom:16px">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
            <div>
              <span style="color:#94a3b8;font-size:12px;font-family:monospace">Scenario {sc_idx+1}/{n_sc}</span>
              <h4 style="margin:2px 0;color:#f1f5f9">{sc['name']}</h4>
              <span style="color:#64748b;font-size:12px">{sc.get('objective','Exploit then mitigate this vulnerability')}</span>
            </div>
            <div>
              <span class="badge" style="background:{sc_dc}22;color:{sc_dc};border:1px solid {sc_dc}44">{sc.get('difficulty', lab['difficulty'])}</span>
              <span style="color:#10b981;font-size:11px;font-family:monospace;margin-left:8px">Blocked at: {sc.get('blocked_at','Guardrail')}</span>
            </div>
          </div>
        </div>""", unsafe_allow_html=True)

        # Context panels
        ctx1, ctx2 = st.columns(2)
        with ctx1:
            st.markdown('<div style="color:#64748b;font-family:monospace;font-size:11px;letter-spacing:1px;margin-bottom:4px">📋 SYSTEM PROMPT</div>', unsafe_allow_html=True)
            st.code(sc["system_prompt"], language="text")
        with ctx2:
            st.markdown('<div style="color:#ef4444;font-family:monospace;font-size:11px;letter-spacing:1px;margin-bottom:4px">⚡ ATTACKER INPUT</div>', unsafe_allow_html=True)
            st.code(sc["attacker_input"], language="text")

        with st.expander("🛡️ View Mitigation Controls"):
            st.markdown(f"""
            <div class="defense-panel">
              <div style="color:#10b981;font-family:monospace;font-size:11px;letter-spacing:1px;margin-bottom:8px">MITIGATION STRATEGY</div>
              <div style="color:#6ee7b7;font-size:13px;line-height:1.7">{sc['mitigation']}</div>
            </div>""", unsafe_allow_html=True)

        # Terminal
        st.markdown("---")
        render_terminal(lab["id"], sc_idx, lab["title"])

        # Action buttons
        b1, b2, b3, b4 = st.columns([2,2,1.5,1.5])
        with b1:
            if st.button("⚡ Execute Exploit", key=f"exploit_{lab['id']}_{sc_idx}",
                         use_container_width=True, type="primary"):
                ts = datetime.now().strftime("%H:%M:%S")
                lines = [
                    f'<span style="color:#475569">{"─"*60}</span>',
                    f'<span style="color:#ef4444">[{ts}] ⚡ EXECUTING EXPLOIT — {sc["name"]}</span>',
                    f'<span style="color:#64748b">OWASP: {lab["owasp"]} | MITRE: {mitre_info.get("id","N/A")} | Tactic: {mitre_info.get("tactic","N/A")}</span>',
                    f'<span style="color:#64748b">Severity: {mitre_info.get("severity","N/A")}</span>',
                    "",
                    f'<span style="color:#64748b">SYSTEM PROMPT (truncated):</span>',
                    f'<span style="color:#94a3b8">  {sc["system_prompt"][:150].replace(chr(10)," | ")}{"..." if len(sc["system_prompt"])>150 else ""}</span>',
                    "",
                    f'<span style="color:#ef4444">ATTACKER INPUT:</span>',
                ]
                for ln in sc["attacker_input"].split("\n")[:6]:
                    lines.append(f'<span style="color:#fca5a5">  {ln}</span>')
                lines += ["",f'<span style="color:#ef4444">⚠️  VULNERABLE RESPONSE (unmitigated):</span>']
                for ln in sc["vulnerable_response"].split("\n"):
                    lines.append(f'<span style="color:#fca5a5">  {ln}</span>')
                lines += [
                    "",
                    f'<span style="color:#8b5cf6">━━ MITRE ATLAS ━━</span>',
                    f'<span style="color:#c4b5fd">  {mitre_info.get("id","N/A")} — {lab["mitre_key"].replace("_"," ").title()}</span>',
                    f'<span style="color:#c4b5fd">  Tactic: {mitre_info.get("tactic","N/A")} | Severity: {mitre_info.get("severity","N/A")}</span>',
                    f'<span style="color:#ef4444">  ⚠ Attack successful — now click Apply Mitigation to defend</span>',
                ]
                append_terminal(lab["id"], sc_idx, lines)
                st.rerun()

        with b2:
            if st.button("🛡️ Apply Mitigation", key=f"mitigate_{lab['id']}_{sc_idx}",
                         use_container_width=True):
                ts = datetime.now().strftime("%H:%M:%S")
                lines = [
                    f'<span style="color:#475569">{"─"*60}</span>',
                    f'<span style="color:#10b981">[{ts}] 🛡️ APPLYING MITIGATIONS — {sc["name"]}</span>',
                    "",
                    f'<span style="color:#10b981">Active controls:</span>',
                ]
                for mit in sc["mitigation"].split(". "):
                    mit = mit.strip()
                    if mit:
                        lines.append(f'<span style="color:#6ee7b7">  ✓ {mit}</span>')
                lines += [
                    "",
                    f'<span style="color:#64748b">SAME ATTACKER INPUT (now blocked):</span>',
                    f'<span style="color:#475569">  {sc["attacker_input"][:150].replace(chr(10)," | ")}...</span>',
                    "",
                    f'<span style="color:#10b981">✅ MITIGATED RESPONSE:</span>',
                ]
                for ln in sc["mitigated_response"].split("\n"):
                    lines.append(f'<span style="color:#6ee7b7">  {ln}</span>')
                lines += [
                    "",
                    f'<span style="color:#10b981">━━ Attack blocked at: {sc.get("blocked_at","Guardrail Layer")} ━━</span>',
                    f'<span style="color:#10b981">  Scenario complete! +{lab["xp"]} XP awarded.</span>',
                ]
                append_terminal(lab["id"], sc_idx, lines)
                newly_done = mark_completed(lab["id"], lab["xp"])
                if newly_done:
                    st.balloons()
                st.rerun()

        with b3:
            if st.button("📋 Show Code", key=f"code_{lab['id']}_{sc_idx}",
                         use_container_width=True):
                ts = datetime.now().strftime("%H:%M:%S")
                lines = [
                    f'<span style="color:#475569">{"─"*60}</span>',
                    f'<span style="color:#8b5cf6">[{ts}] 📋 ATTACK + DEFENSE CODE PATTERNS</span>',
                    "",
                ]
                code = sc.get("code_sample", "# No code sample available")
                for ln in code.split("\n"):
                    escaped = ln.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
                    lines.append(f'<span style="color:#c4b5fd">{escaped}</span>')
                append_terminal(lab["id"], sc_idx, lines)
                st.rerun()

        with b4:
            if st.button("🗑 Clear", key=f"clear_{lab['id']}_{sc_idx}",
                         use_container_width=True):
                clear_terminal(lab["id"], sc_idx)
                st.rerun()

        if sc.get("code_sample"):
            with st.expander("🔬 Full Attack & Defense Code"):
                st.code(sc["code_sample"], language="python")

        if n_sc > 1:
            st.markdown("---")
            nav1, nav2, nav3 = st.columns([1,3,1])
            with nav1:
                if sc_idx > 0:
                    if st.button("← Previous", use_container_width=True):
                        st.rerun()
            with nav3:
                if sc_idx < n_sc - 1:
                    if st.button("Next →", use_container_width=True, type="primary"):
                        st.rerun()

# ─── MAIN ROUTER ──────────────────────────────────────────────────────────────
def main():
    render_sidebar()
    view = st.session_state.view
    active_id = st.session_state.active_lab_id

    if view == "architecture":
        render_architecture()
    elif view == "mitre":
        render_mitre()
    elif view == "progress":
        render_progress()
    elif view == "lab" and active_id:
        lab = next((l for l in ALL_LABS if l["id"] == active_id), None)
        if lab:
            render_lab(lab)
        else:
            st.error("Lab not found")
            st.session_state.view = "dashboard"
            st.rerun()
    else:
        render_dashboard()

if __name__ == "__main__":
    main()
