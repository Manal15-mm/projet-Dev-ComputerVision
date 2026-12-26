import streamlit as st
import requests
from collections import Counter

API = "http://backend:8000"

st.set_page_config(
    page_title="GestoAI",
    page_icon="🖐️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============ CSS ============
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

    html, body, [class*="css"], .stApp, .stMarkdown, .stText {
        font-family: 'Inter', sans-serif !important;
        color: #1e293b !important;
    }
    .stApp { background: #f5f7fb !important; }
    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 3rem !important;
        max-width: 1350px !important;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* SIDEBAR */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1f3a 0%, #141829 100%) !important;
        border-right: 1px solid rgba(255,255,255,0.06);
        width: 300px !important;
    }
    section[data-testid="stSidebar"] > div { background: transparent !important; }
    section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
    section[data-testid="stSidebar"] .stTextInput > div > div > input {
        background: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
        padding: 10px 14px !important;
        font-size: 14px !important;
    }
    section[data-testid="stSidebar"] .stTextInput > div > div > input::placeholder {
        color: #94a3b8 !important;
    }
    section[data-testid="stSidebar"] .stTextInput label {
        color: #cbd5e1 !important;
        font-size: 12px !important;
        font-weight: 600 !important;
    }
    section[data-testid="stSidebar"] .stButton button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 10px 18px !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        width: 100% !important;
        transition: all 0.25s ease !important;
    }
    section[data-testid="stSidebar"] .stButton button:hover {
        transform: translateY(-1px);
        box-shadow: 0 8px 20px rgba(99,102,241,0.4) !important;
    }
    section[data-testid="stSidebar"] .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background: rgba(255,255,255,0.05);
        padding: 4px;
        border-radius: 10px;
    }
    section[data-testid="stSidebar"] .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        color: #94a3b8 !important;
        font-size: 13px !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
        padding: 8px 12px !important;
    }
    section[data-testid="stSidebar"] .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: #ffffff !important;
    }

    /* KPI CARDS */
    .kpi-card {
        background: #ffffff;
        border-radius: 16px;
        padding: 24px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 1px 3px rgba(15,23,42,0.04);
        transition: all 0.25s ease;
    }
    .kpi-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 12px 28px rgba(99,102,241,0.12);
        border-color: #c7d2fe;
    }
    .kpi-label {
        color: #64748b;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.2px;
        text-transform: uppercase;
        margin-bottom: 10px;
    }
    .kpi-value {
        color: #0f172a;
        font-size: 32px;
        font-weight: 800;
        line-height: 1;
        margin: 0;
    }
    .kpi-sub {
        color: #94a3b8;
        font-size: 12px;
        margin-top: 8px;
    }

    /* SECTION CARDS */
    .section-card {
        background: #ffffff;
        border-radius: 20px;
        padding: 32px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 1px 3px rgba(15,23,42,0.04);
    }
    .section-title {
        color: #0f172a !important;
        font-size: 22px;
        font-weight: 800;
        margin: 0 0 6px 0;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .section-subtitle {
        color: #64748b !important;
        font-size: 14px;
        margin: 0 0 20px 0;
    }

    /* INPUTS */
    .stTextInput > div > div > input,
    .stSelectbox > div > div,
    .stRadio label {
        color: #0f172a !important;
    }
    .stTextInput > div > div > input {
        background: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 10px !important;
    }
    .stFileUploader > div {
        background: #f8fafc !important;
        border: 2px dashed #c7d2fe !important;
        border-radius: 14px !important;
    }
    .stFileUploader label { color: #0f172a !important; }

    .stButton button[kind="primary"] {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 28px !important;
        font-weight: 700 !important;
        font-size: 15px !important;
        box-shadow: 0 4px 15px rgba(99,102,241,0.3) !important;
        transition: all 0.25s ease !important;
    }
    .stButton button[kind="primary"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(99,102,241,0.45) !important;
    }

    .stRadio > div {
        background: #f1f5f9;
        padding: 6px;
        border-radius: 12px;
        display: inline-flex;
    }
    .stRadio > div > label {
        color: #475569 !important;
        font-weight: 600 !important;
        padding: 8px 16px !important;
        border-radius: 8px !important;
    }

    /* PREDICTION CARD */
    .prediction-card {
        background: linear-gradient(135deg, #059669 0%, #10b981 100%);
        padding: 32px;
        border-radius: 20px;
        color: white;
        text-align: center;
        box-shadow: 0 20px 50px rgba(16,185,129,0.35);
        margin-top: 20px;
    }
    .prediction-card .gesture-name {
        font-size: 36px;
        font-weight: 800;
        margin: 0;
        letter-spacing: 0.5px;
        color: #ffffff !important;
    }
    .prediction-card .confidence {
        font-size: 16px;
        margin: 12px 0 0 0;
        color: rgba(255,255,255,0.95) !important;
    }
    .prediction-card .latency-badge {
        display: inline-block;
        background: rgba(255,255,255,0.25);
        padding: 6px 16px;
        border-radius: 20px;
        font-size: 13px;
        font-weight: 600;
        margin-top: 16px;
        color: #ffffff !important;
    }

    /* HISTORIQUE */
    .hist-item {
        background: #ffffff;
        padding: 14px 18px;
        border-radius: 12px;
        margin-bottom: 10px;
        border: 1px solid #e2e8f0;
        border-left: 4px solid #6366f1;
        display: flex;
        justify-content: space-between;
        align-items: center;
        transition: all 0.2s ease;
    }
    .hist-item:hover {
        border-color: #c7d2fe;
        box-shadow: 0 4px 12px rgba(99,102,241,0.1);
    }
    .hist-gesture {
        font-weight: 700;
        color: #0f172a !important;
        font-size: 14px;
    }
    .hist-source {
        color: #94a3b8 !important;
        font-size: 12px;
        margin-left: 8px;
        font-weight: 500;
    }
    .hist-conf {
        font-weight: 800;
        color: #0f172a !important;
        font-size: 14px;
    }

    .stAlert {
        border-radius: 12px !important;
        color: #0f172a !important;
    }
    .stAlert p { color: #0f172a !important; }
</style>
""", unsafe_allow_html=True)

# ============ SESSION ============
for k in ("token", "api_key", "email"):
    if k not in st.session_state:
        st.session_state[k] = None

def auth_headers():
    return {"Authorization": f"Bearer {st.session_state.token}"} if st.session_state.token else {}

def parse_error(r):
    try:
        j = r.json()
        if isinstance(j, dict) and "detail" in j:
            return str(j["detail"])
        return str(j)
    except Exception:
        return f"Erreur HTTP {r.status_code} : {r.text[:200]}"

def is_logged_in():
    return bool(st.session_state.token)

# ============ SIDEBAR ============
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 10px 0 18px 0;'>
        <div style='font-size: 48px; line-height: 1;'>🖐️</div>
        <h2 style='margin: 10px 0 4px 0; font-size: 22px; font-weight: 800; color:#ffffff !important;'>GestoAI</h2>
        <p style='color: #94a3b8; font-size: 11px; margin: 0; letter-spacing: 1px; text-transform: uppercase;'>
            Computer Vision · IA
        </p>
    </div>
    """, unsafe_allow_html=True)

    if not is_logged_in():
        tab1, tab2 = st.tabs(["Connexion", "Inscription"])

        with tab1:
            email = st.text_input("Email", key="li_email", placeholder="exemple@mail.com")
            pwd = st.text_input("Mot de passe", type="password", key="li_pwd", placeholder="••••••••")
            if st.button("Se connecter", key="btn_login"):
                try:
                    r = requests.post(
                        f"{API}/auth/login",
                        data={"username": email, "password": pwd},
                        timeout=10,
                    )
                    if r.status_code == 200:
                        st.session_state.token = r.json()["access_token"]
                        st.session_state.email = email
                        st.success("✅ Connecté !")
                        st.rerun()
                    else:
                        st.error(f"❌ {parse_error(r)}")
                except Exception as e:
                    st.error(f"❌ Erreur réseau : {e}")

        with tab2:
            email2 = st.text_input("Email", key="reg_email", placeholder="exemple@mail.com")
            pwd2 = st.text_input("Mot de passe", type="password", key="reg_pwd", placeholder="••••••••")
            if st.button("Créer mon compte", key="btn_register"):
                try:
                    r = requests.post(
                        f"{API}/auth/register",
                        json={"email": email2, "password": pwd2},
                        timeout=10,
                    )
                    if r.status_code == 200:
                        st.success("✅ Compte créé ! Connectez-vous.")
                    else:
                        st.error(f"❌ {parse_error(r)}")
                except Exception as e:
                    st.error(f"❌ Erreur réseau : {e}")
    else:
        st.markdown(f"""
        <div style='background: rgba(16,185,129,0.15);
                    border: 1px solid rgba(16,185,129,0.4);
                    padding: 16px; border-radius: 12px;
                    text-align: center; margin-bottom: 16px;'>
            <div style='font-size: 28px;'>👤</div>
            <div style='font-weight: 700; font-size: 13px; margin-top: 8px; color:#ffffff !important;'>
                {st.session_state.email}
            </div>
            <div style='font-size: 10px; color: #10b981 !important; font-weight: 700;
                        margin-top: 4px; letter-spacing: 1px;'>
                ● CONNECTÉ
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("🚪 Se déconnecter", key="btn_logout"):
            for k in ("token", "api_key", "email"):
                st.session_state[k] = None
            st.rerun()

# ============ HERO ============
st.markdown("""
<div style="background: linear-gradient(135deg, #1e1b4b 0%, #312e81 50%, #4c1d95 100%);
            border-radius: 24px; padding: 48px 44px; margin-bottom: 28px;
            position: relative; overflow: hidden;
            box-shadow: 0 20px 60px rgba(30,27,75,0.25);">
    <div style="position: absolute; top: -100px; right: -80px;
                width: 400px; height: 400px;
                background: radial-gradient(circle, rgba(139,92,246,0.3), transparent 70%);
                border-radius: 50%;"></div>
    <div style="position: absolute; bottom: -120px; left: -60px;
                width: 300px; height: 300px;
                background: radial-gradient(circle, rgba(99,102,241,0.25), transparent 70%);
                border-radius: 50%;"></div>
    <div style="color: #a5b4fc; font-size: 11px; font-weight: 700;
                letter-spacing: 2.5px; text-transform: uppercase;
                margin-bottom: 14px; position: relative;">
        🖐️ COMPUTER VISION · RECONNAISSANCE GESTUELLE
    </div>
    <h1 style="color: #ffffff; font-size: 40px; font-weight: 800;
               line-height: 1.1; margin: 0 0 20px 0; position: relative;">
        Vos mains parlent,<br>l'IA les comprend.
    </h1>
    <div style="display: inline-flex; align-items: center; gap: 8px;
                background: rgba(255,255,255,0.15);
                border: 1px solid rgba(255,255,255,0.2);
                color: #ffffff; padding: 8px 16px; border-radius: 30px;
                font-size: 13px; font-weight: 600; position: relative;">
        ⚡ MediaPipe + Scikit-Learn
    </div>
</div>
""", unsafe_allow_html=True)

# ============ ÉCRAN D'ACCUEIL ============
if not is_logged_in():
    st.markdown("""
    <div class="section-card" style="text-align: center; padding: 60px 40px;">
        <div style="font-size: 72px; margin-bottom: 16px;">👋</div>
        <h2 style="color: #0f172a; font-size: 26px; font-weight: 800; margin-bottom: 8px;">
            Bienvenue sur GestoAI
        </h2>
        <p style="color: #64748b; font-size: 15px; margin-bottom: 32px;">
            Connectez-vous ou créez un compte dans la barre latérale pour commencer.
        </p>
        <div style="display: flex; justify-content: center; gap: 20px; flex-wrap: wrap;">
            <div class="kpi-card" style="min-width: 160px; text-align: center;">
                <div style="font-size: 32px;">🎯</div>
                <div class="kpi-label" style="margin-top: 10px;">Classes</div>
                <div class="kpi-value" style="font-size: 28px;">10</div>
                <div class="kpi-sub">gestes</div>
            </div>
            <div class="kpi-card" style="min-width: 160px; text-align: center;">
                <div style="font-size: 32px;">⚡</div>
                <div class="kpi-label" style="margin-top: 10px;">Latence</div>
                <div class="kpi-value" style="font-size: 28px;">&lt;200ms</div>
                <div class="kpi-sub">CPU</div>
            </div>
            <div class="kpi-card" style="min-width: 160px; text-align: center;">
                <div style="font-size: 32px;">🤖</div>
                <div class="kpi-label" style="margin-top: 10px;">Features</div>
                <div class="kpi-value" style="font-size: 28px;">63</div>
                <div class="kpi-sub">landmarks</div>
            </div>
            <div class="kpi-card" style="min-width: 160px; text-align: center;">
                <div style="font-size: 32px;">🔒</div>
                <div class="kpi-label" style="margin-top: 10px;">Sécurité</div>
                <div class="kpi-value" style="font-size: 22px;">JWT</div>
                <div class="kpi-sub">+ API Key</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ============ DASHBOARD ============
try:
    r_stats = requests.get(f"{API}/stats", headers=auth_headers(), timeout=10)
    stats_data = r_stats.json() if r_stats.status_code == 200 else {"total": 0, "top_gestures": {}}
except Exception:
    stats_data = {"total": 0, "top_gestures": {}}

try:
    r_hist = requests.get(f"{API}/history?limit=10", headers=auth_headers(), timeout=10)
    history_data = r_hist.json() if r_hist.status_code == 200 else []
except Exception:
    history_data = []

total = stats_data.get("total", 0)
top_gestures = stats_data.get("top_gestures", {})
top_g = max(top_gestures.items(), key=lambda x: x[1]) if top_gestures else ("—", 0)

k1, k2, k3, k4 = st.columns(4, gap="medium")

with k1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Total prédictions</div>
        <div class="kpi-value">{total}</div>
        <div class="kpi-sub">depuis votre compte</div>
    </div>
    """, unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Geste favori</div>
        <div class="kpi-value" style="font-size: 20px;">{top_g[0]}</div>
        <div class="kpi-sub">{top_g[1]} prédictions</div>
    </div>
    """, unsafe_allow_html=True)

with k3:
    st.markdown("""
    <div class="kpi-card">
        <div class="kpi-label">Classes</div>
        <div class="kpi-value">10</div>
        <div class="kpi-sub">gestes reconnus</div>
    </div>
    """, unsafe_allow_html=True)

with k4:
    st.markdown("""
    <div class="kpi-card">
        <div class="kpi-label">Modèle</div>
        <div class="kpi-value" style="font-size: 20px;">RF / SVM</div>
        <div class="kpi-sub">MediaPipe · 21 pts</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)

col_left, col_right = st.columns([1.4, 1], gap="large")

with col_left:
    st.markdown("""
    <div class="section-card" style="padding-bottom: 24px;">
        <div class="section-title">📸 Nouvelle prédiction</div>
        <div class="section-subtitle">Uploadez une image, utilisez la webcam ou une vidéo</div>
    """, unsafe_allow_html=True)

    source = st.radio(
        "Source",
        ["📤 Upload image", "📷 Webcam", "📹 Vidéo"],
        horizontal=True,
        label_visibility="collapsed",
    )

    file_bytes = None
    file_name = "image.jpg"
    video_bytes = None
    video_name = "video.mp4"

    if source == "📤 Upload image":
        f = st.file_uploader("Image de main", type=["jpg", "jpeg", "png"], label_visibility="collapsed")
        if f:
            file_bytes = f.getvalue()
            file_name = f.name
            st.image(f, width=320)

    elif source == "📷 Webcam":
        img = st.camera_input("Prenez une photo")
        if img:
            file_bytes = img.getvalue()
            file_name = "webcam.jpg"

    elif source == "📹 Vidéo":
        vf = st.file_uploader(
            "Vidéo de gestes",
            type=["mp4", "avi", "mov", "webm"],
            label_visibility="collapsed",
            key="video_uploader",
        )
        if vf:
            video_bytes = vf.getvalue()
            video_name = vf.name
            st.video(vf)

    # ---- Prédiction IMAGE / WEBCAM ----
    if file_bytes and st.button("🔮 Prédire le geste", type="primary", key="btn_predict"):
        with st.spinner("🧠 Analyse..."):
            try:
                r = requests.post(
                    f"{API}/predict",
                    files={"file": (file_name, file_bytes, "image/jpeg")},
                    headers=auth_headers(),
                    timeout=30,
                )
                if r.status_code == 200:
                    d = r.json()
                    conf = d["confidence"] * 100
                    st.markdown(f"""
                    <div class="prediction-card">
                        <div style="font-size: 40px;">🎯</div>
                        <p class="gesture-name">{d['gesture']}</p>
                        <p class="confidence">Confiance : <b>{conf:.1f}%</b></p>
                        <div class="latency-badge">⏱️ {d['latency_ms']:.0f} ms</div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.progress(min(conf / 100, 1.0))
                    if conf > 80:
                        st.success("✅ Prédiction fiable")
                    elif conf > 50:
                        st.warning("⚠️ Prédiction probable — ajustez la position")
                    else:
                        st.error("❌ Confiance faible — repositionnez la main")
                else:
                    st.error(f"❌ {parse_error(r)}")
            except Exception as e:
                st.error(f"❌ Erreur : {e}")

    # ---- Prédiction VIDÉO ----
    if video_bytes and st.button("🎬 Analyser la vidéo", type="primary", key="btn_predict_video"):
        with st.spinner("🧠 Analyse de la vidéo en cours (10-30 sec)..."):
            try:
                r = requests.post(
                    f"{API}/predict_video",
                    files={"file": (video_name, video_bytes, "video/mp4")},
                    headers=auth_headers(),
                    timeout=120,
                )
                if r.status_code == 200:
                    d = r.json()
                    conf = d["confidence"] * 100
                    st.markdown(f"""
                    <div class="prediction-card">
                        <div style="font-size: 40px;">🎬</div>
                        <p class="gesture-name">{d['gesture']}</p>
                        <p class="confidence">Confiance moyenne : <b>{conf:.1f}%</b></p>
                        <div class="latency-badge">🎞️ {d['frames_analysed']} frames / {d['duration_s']}s</div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.progress(min(conf / 100, 1.0))

                    if conf > 80:
                        st.success("✅ Prédiction fiable")
                    elif conf > 50:
                        st.warning("⚠️ Prédiction probable")
                    else:
                        st.error("❌ Confiance faible")

                    timeline = d.get("timeline", [])
                    if timeline:
                        counts = Counter(t["gesture"] for t in timeline)
                        st.markdown("**📊 Timeline des gestes détectés :**")
                        for g, c in counts.most_common():
                            st.markdown(f"- `{g}` : **{c}** frames")
                        st.caption(
                            f"Meilleure frame : {d['best_frame_gesture']} "
                            f"({d['best_frame_confidence']*100:.1f}%)"
                        )
                else:
                    st.error(f"❌ {parse_error(r)}")
            except Exception as e:
                st.error(f"❌ Erreur : {e}")

    st.markdown("</div>", unsafe_allow_html=True)

with col_right:
    st.markdown("""
    <div class="section-card">
        <div class="section-title">🕑 Historique récent</div>
        <div class="section-subtitle">Vos 10 dernières prédictions</div>
    """, unsafe_allow_html=True)

    if not history_data:
        st.markdown("""
        <div style="text-align: center; padding: 30px; color: #94a3b8;">
            <div style="font-size: 40px; margin-bottom: 8px;">📭</div>
            <p style="margin: 0;">Aucune prédiction pour le moment</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        for p in history_data:
            conf = p["confidence"] * 100
            color = "#10b981" if conf > 80 else ("#f59e0b" if conf > 50 else "#ef4444")
            st.markdown(f"""
            <div class="hist-item" style="border-left-color: {color};">
                <div>
                    <span class="hist-gesture">{p['gesture']}</span>
                    <span class="hist-source">{p['source']}</span>
                </div>
                <div class="hist-conf">{conf:.0f}%</div>
            </div>
            """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)