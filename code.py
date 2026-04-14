import streamlit as st
import openai
import base64
import json
import re
from PIL import Image
import io

# ─────────────────────────────────────────────
#  CONFIG & STYLE
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="SmartChef 🥗",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
/* ── Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=DM+Sans:wght@300;400;500;600&display=swap');

/* ── Reset & Base ── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [data-testid="stAppViewContainer"] {
    background: #0d1f1a !important;
    font-family: 'DM Sans', sans-serif;
    color: #e8f0e9;
}

/* ── Main container ── */
[data-testid="stAppViewContainer"] > .main .block-container {
    padding: 2rem 2rem 6rem;
    max-width: 860px;
    margin: 0 auto;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(160deg, #0a2218 0%, #0d2e1e 100%) !important;
    border-right: 1px solid #1e4030 !important;
}
[data-testid="stSidebar"] .stMarkdown p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stSlider label {
    color: #a8d4b8 !important;
    font-family: 'DM Sans', sans-serif;
}
[data-testid="stSidebar"] h2 {
    color: #5ddd8a !important;
    font-family: 'Playfair Display', serif;
}

/* ── Hero Header ── */
.hero-block {
    background: linear-gradient(135deg, #0f3325 0%, #1a5c3a 50%, #0f3325 100%);
    border: 1px solid #2a6645;
    border-radius: 20px;
    padding: 2.5rem 2rem 2rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
    text-align: center;
}
.hero-block::before {
    content: '';
    position: absolute;
    top: -60px; left: -60px;
    width: 200px; height: 200px;
    background: radial-gradient(circle, rgba(93,221,138,0.15) 0%, transparent 70%);
    pointer-events: none;
}
.hero-block::after {
    content: '';
    position: absolute;
    bottom: -40px; right: -40px;
    width: 160px; height: 160px;
    background: radial-gradient(circle, rgba(34,197,94,0.12) 0%, transparent 70%);
    pointer-events: none;
}
.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: clamp(2rem, 5vw, 3.2rem);
    font-weight: 900;
    background: linear-gradient(90deg, #5ddd8a 0%, #a3f0c0 50%, #5ddd8a 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.1;
    margin-bottom: 0.5rem;
}
.hero-sub {
    color: #7ab890;
    font-size: 1.05rem;
    font-weight: 300;
    letter-spacing: 0.02em;
}

/* ── Section cards ── */
.section-card {
    background: #0f2d20;
    border: 1px solid #1e4a30;
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1.5rem;
}
.section-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.3rem;
    color: #5ddd8a;
    margin-bottom: 0.8rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

/* ── Recipe output ── */
.recipe-card {
    background: linear-gradient(145deg, #0f3325 0%, #122b1e 100%);
    border: 1px solid #2a6645;
    border-radius: 20px;
    padding: 2rem;
    margin-top: 1.5rem;
    animation: fadeSlideIn 0.6s ease forwards;
}
@keyframes fadeSlideIn {
    from { opacity: 0; transform: translateY(20px); }
    to   { opacity: 1; transform: translateY(0); }
}
.recipe-title {
    font-family: 'Playfair Display', serif;
    font-size: clamp(1.5rem, 4vw, 2rem);
    font-weight: 700;
    color: #a3f0c0;
    margin-bottom: 1.2rem;
    line-height: 1.2;
}
.badge-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.7rem;
    margin-bottom: 1.5rem;
}
.badge {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.45rem 0.9rem;
    border-radius: 50px;
    font-size: 0.88rem;
    font-weight: 500;
    letter-spacing: 0.01em;
}
.badge-green  { background: rgba(93,221,138,0.15); color: #5ddd8a; border: 1px solid #2d7a50; }
.badge-orange { background: rgba(251,146,60,0.15); color: #fb923c; border: 1px solid #7a4a20; }
.badge-blue   { background: rgba(96,165,250,0.15); color: #60a5fa; border: 1px solid #2a4a7a; }
.badge-purple { background: rgba(192,132,252,0.15); color: #c084fc; border: 1px solid #5a3a7a; }

.macro-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(100px, 1fr));
    gap: 0.8rem;
    margin-bottom: 1.5rem;
}
.macro-box {
    background: #0a1f16;
    border: 1px solid #1e4030;
    border-radius: 12px;
    padding: 0.8rem 0.5rem;
    text-align: center;
}
.macro-value {
    font-size: 1.4rem;
    font-weight: 600;
    color: #5ddd8a;
    line-height: 1;
}
.macro-label {
    font-size: 0.72rem;
    color: #6b9a7e;
    margin-top: 0.3rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

.steps-list { list-style: none; padding: 0; }
.step-item {
    display: flex;
    gap: 1rem;
    padding: 0.9rem 0;
    border-bottom: 1px solid #1a3828;
    align-items: flex-start;
}
.step-item:last-child { border-bottom: none; }
.step-number {
    min-width: 32px; height: 32px;
    background: linear-gradient(135deg, #2a6645, #1e4a30);
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-weight: 700; font-size: 0.85rem; color: #a3f0c0;
    flex-shrink: 0;
}
.step-text { color: #c8e6d0; font-size: 0.95rem; line-height: 1.55; }
.step-duration {
    font-size: 0.78rem;
    color: #fb923c;
    font-weight: 500;
    margin-top: 0.25rem;
}

/* ── Savings highlight ── */
.savings-banner {
    background: linear-gradient(90deg, rgba(93,221,138,0.12) 0%, rgba(34,197,94,0.06) 100%);
    border: 1px solid #2a6645;
    border-left: 4px solid #5ddd8a;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin-bottom: 1.5rem;
    display: flex;
    align-items: center;
    gap: 0.8rem;
}
.savings-text {
    font-size: 1.05rem;
    font-weight: 500;
    color: #a3f0c0;
}

/* ── Streamlit widgets override ── */
.stTextArea textarea {
    background: #0a1f16 !important;
    border: 1px solid #1e4a30 !important;
    border-radius: 10px !important;
    color: #e8f0e9 !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stTextArea textarea:focus {
    border-color: #5ddd8a !important;
    box-shadow: 0 0 0 2px rgba(93,221,138,0.15) !important;
}
div[data-testid="stCameraInput"] {
    border: 1.5px dashed #2a6645 !important;
    border-radius: 14px !important;
    overflow: hidden;
}

/* ── Button ── */
.stButton > button {
    background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
    color: #0d1f1a !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    border: none !important;
    border-radius: 50px !important;
    padding: 0.7rem 2.5rem !important;
    width: 100% !important;
    letter-spacing: 0.03em !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 4px 20px rgba(34,197,94,0.3) !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 30px rgba(34,197,94,0.45) !important;
}

/* ── Premium banner (footer) ── */
.premium-banner {
    position: fixed;
    bottom: 0; left: 0; right: 0;
    background: linear-gradient(90deg, #1a0a2e 0%, #2d1060 50%, #1a0a2e 100%);
    border-top: 1px solid #5b21b6;
    padding: 0.85rem 1.5rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.7rem;
    z-index: 9999;
}
.premium-text {
    font-family: 'DM Sans', sans-serif;
    color: #d8b4fe;
    font-size: 0.92rem;
}
.premium-text strong { color: #c084fc; }
.premium-btn {
    background: linear-gradient(135deg, #7c3aed 0%, #5b21b6 100%);
    color: white !important;
    border: none !important;
    border-radius: 50px !important;
    padding: 0.45rem 1.4rem !important;
    font-weight: 700 !important;
    font-size: 0.88rem !important;
    cursor: pointer;
    letter-spacing: 0.03em;
    box-shadow: 0 4px 15px rgba(124,58,237,0.4);
    text-decoration: none;
    white-space: nowrap;
    transition: all 0.2s ease;
}
.premium-btn:hover { opacity: 0.85; transform: translateY(-1px); }

/* ── Spinner override ── */
.stSpinner > div { border-top-color: #5ddd8a !important; }

/* ── Selectbox & slider colors ── */
[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] > div {
    background: #0a2218 !important;
    border-color: #1e4030 !important;
    color: #a8d4b8 !important;
}
[data-testid="stSidebar"] .stSlider [role="slider"] { background: #5ddd8a !important; }

/* ── Error / info boxes ── */
.stAlert { border-radius: 10px !important; }

/* ── Mobile tweaks ── */
@media (max-width: 640px) {
    [data-testid="stAppViewContainer"] > .main .block-container { padding: 1rem 1rem 6rem; }
    .macro-grid { grid-template-columns: repeat(2, 1fr); }
    .premium-banner { padding: 0.7rem 1rem; }
    .premium-text { font-size: 0.8rem; }
}
</style>
"""

PREMIUM_BANNER = """
<div class="premium-banner">
    <div class="premium-text">
        ✨ <strong>Version Premium :</strong> Débloquez le planning repas de la semaine, la liste de courses auto & le suivi nutritionnel complet.
    </div>
    <a class="premium-btn" href="#" onclick="alert('🚀 Page de paiement bientôt disponible ! Merci de votre intérêt.')">
        Passer Premium — 4,99€/mois ✨
    </a>
</div>
"""


# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────

def get_openai_client() -> openai.OpenAI:
    # On demande à Streamlit d'aller chercher la clé dans ses paramètres cachés
    try:
        api_key = st.secrets["OPENAI_API_KEY"]
    except:
        st.error("Clé API introuvable dans les secrets.")
        st.stop()
    return openai.OpenAI(api_key=api_key)

def image_to_base64(image_bytes: bytes) -> str:
    return base64.b64encode(image_bytes).decode("utf-8")


def build_system_prompt(goal: str, budget: float) -> str:
    return f"""
Tu es SmartChef, un chef cuisinier expert anti-gaspi et nutritionniste passionné.
Objectif prioritaire de l'utilisateur : **{goal}**.
Budget estimé disponible dans le frigo : **{budget:.2f} €**.

Règles absolues :
1. Utilise TOUS les ingrédients fournis — aucun gaspillage.
2. Réponds UNIQUEMENT avec un objet JSON valide, sans markdown, sans texte autour.
3. La structure JSON doit être exactement :

{{
  "title": "Nom accrocheur de la recette",
  "tagline": "Courte phrase poétique/appétissante (max 12 mots)",
  "savings": 4.50,
  "savings_label": "Vous avez sauvé 4.50 € d'ingrédients qui allaient être gaspillés !",
  "health_score": 82,
  "calories": 420,
  "proteins_g": 28,
  "carbs_g": 45,
  "fat_g": 12,
  "fiber_g": 6,
  "prep_time_min": 10,
  "cook_time_min": 20,
  "difficulty": "Facile",
  "servings": 2,
  "steps": [
    {{"step": 1, "title": "Titre court", "instruction": "Description détaillée.", "duration_min": 5}},
    {{"step": 2, "title": "Titre court", "instruction": "Description détaillée.", "duration_min": 15}}
  ]
}}

Adapte les conseils nutritionnels et le choix de recette à l'objectif : {goal}.
Génère au moins 5 étapes de préparation variées, avec des durées réalistes.
Le score santé (health_score) est sur 100 — sois honnête.
""".strip()


def call_openai(
    client: openai.OpenAI,
    ingredients_text: str,
    goal: str,
    budget: float,
    image_b64: str | None = None,
) -> dict:
    """Appelle gpt-4o-mini (vision si image) et retourne le JSON parsé."""

    system_prompt = build_system_prompt(goal, budget)

    user_content: list = []

    if image_b64:
        user_content.append({
            "type": "image_url",
            "image_url": {
                "url": f"data:image/jpeg;base64,{image_b64}",
                "detail": "low",
            },
        })
        user_content.append({
            "type": "text",
            "text": (
                f"Voici une photo de mon frigo/placards. Identifie tous les ingrédients visibles, "
                f"puis combine-les avec ceux-ci (si listés) : {ingredients_text or 'aucun ajout manuel'}. "
                "Génère la meilleure recette anti-gaspi possible."
            ),
        })
    else:
        user_content.append({
            "type": "text",
            "text": (
                f"Voici mes ingrédients disponibles : {ingredients_text}. "
                "Génère la meilleure recette anti-gaspi possible."
            ),
        })

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        max_tokens=1400,
        temperature=0.85,
        response_format={"type": "json_object"},
    )

    raw = response.choices[0].message.content
    return json.loads(raw)


def render_recipe(data: dict):
    """Affiche la carte recette à partir du JSON reçu."""

    st.markdown(
        f"""
        <div class="recipe-card">
          <div class="recipe-title">🍽️ {data.get('title', 'Recette surprise')}</div>
          <div style="color:#7ab890;font-style:italic;margin-bottom:1.2rem;font-size:0.95rem;">
            {data.get('tagline', '')}
          </div>

          <div class="savings-banner">
            <span style="font-size:1.6rem;">💚</span>
            <span class="savings-text">{data.get('savings_label', '')}</span>
          </div>

          <div class="badge-row">
            <span class="badge badge-green">⏱️ Prépa : {data.get('prep_time_min', '?')} min</span>
            <span class="badge badge-orange">🔥 Cuisson : {data.get('cook_time_min', '?')} min</span>
            <span class="badge badge-blue">👥 {data.get('servings', 2)} personnes</span>
            <span class="badge badge-purple">📊 Difficulté : {data.get('difficulty', 'Facile')}</span>
            <span class="badge badge-green">❤️ Score santé : {data.get('health_score', '—')}/100</span>
          </div>

          <div class="section-title">📊 Valeurs nutritionnelles (par portion)</div>
          <div class="macro-grid">
            <div class="macro-box">
              <div class="macro-value">{data.get('calories', '—')}</div>
              <div class="macro-label">Calories</div>
            </div>
            <div class="macro-box">
              <div class="macro-value">{data.get('proteins_g', '—')}g</div>
              <div class="macro-label">Protéines</div>
            </div>
            <div class="macro-box">
              <div class="macro-value">{data.get('carbs_g', '—')}g</div>
              <div class="macro-label">Glucides</div>
            </div>
            <div class="macro-box">
              <div class="macro-value">{data.get('fat_g', '—')}g</div>
              <div class="macro-label">Lipides</div>
            </div>
            <div class="macro-box">
              <div class="macro-value">{data.get('fiber_g', '—')}g</div>
              <div class="macro-label">Fibres</div>
            </div>
          </div>

          <div class="section-title" style="margin-top:1.2rem;">👨‍🍳 Étapes de préparation</div>
          <ul class="steps-list">
        """,
        unsafe_allow_html=True,
    )

    steps = data.get("steps", [])
    for s in steps:
        st.markdown(
            f"""
            <li class="step-item">
              <div class="step-number">{s.get('step', '?')}</div>
              <div>
                <div class="step-text"><strong>{s.get('title', '')}</strong> — {s.get('instruction', '')}</div>
                <div class="step-duration">⏱ {s.get('duration_min', '?')} min</div>
              </div>
            </li>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("</ul></div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────

def render_sidebar() -> tuple[str, float]:
    with st.sidebar:
        st.markdown("## ⚙️ Mes objectifs")
        st.markdown("---")

        goal = st.selectbox(
            "🎯 Objectif principal",
            options=[
                "⚖️ Perte de poids",
                "💰 Économies max",
                "💪 Gain de muscle",
                "🌿 Alimentation saine",
                "⚡ Repas rapide",
            ],
            index=0,
        )

        budget = st.slider(
            "💶 Valeur estimée des ingrédients (€)",
            min_value=1.0,
            max_value=30.0,
            value=8.0,
            step=0.5,
            help="Estimation de la valeur totale des restes dans votre frigo.",
        )

        st.markdown("---")
        st.markdown(
            "**🧠 Comment ça marche ?**\n\n"
            "1. 📸 Prenez une photo de votre frigo\n"
            "2. ✍️ Ou listez vos ingrédients\n"
            "3. 🚀 L'IA génère une recette sur mesure\n"
            "4. 💚 Zéro gaspillage garanti !"
        )
        st.markdown("---")
        st.markdown(
            "<small style='color:#4a7a5e;'>"
            "SmartChef MVP · Propulsé par GPT-4o mini"
            "</small>",
            unsafe_allow_html=True,
        )

    return goal, budget


# ─────────────────────────────────────────────
#  MAIN APP
# ─────────────────────────────────────────────

def main():
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    # Sidebar
    goal, budget = render_sidebar()

    # Hero
    st.markdown(
        """
        <div class="hero-block">
          <div class="hero-title">🥗 SmartChef</div>
          <div class="hero-sub">Cuisinez malin · Gaspillez zéro · Mangez mieux</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Scan du frigo ──
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📸 Scanner votre frigo</div>', unsafe_allow_html=True)
    st.markdown(
        "<small style='color:#6b9a7e;'>Prenez une photo de votre frigo ou de vos placards — l'IA identifie automatiquement les ingrédients.</small>",
        unsafe_allow_html=True,
    )
    photo = st.camera_input("", label_visibility="collapsed")
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Ingrédients manuels ──
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">✍️ Ajouter des ingrédients manuellement</div>', unsafe_allow_html=True)
    st.markdown(
        "<small style='color:#6b9a7e;'>Complétez la liste ou utilisez uniquement le texte si pas de photo.</small>",
        unsafe_allow_html=True,
    )
    ingredients_text = st.text_area(
        "",
        placeholder="Ex : 3 œufs, 1 courgette, du fromage de chèvre, des tomates cerises, herbes de Provence...",
        height=110,
        label_visibility="collapsed",
    )
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Validation ──
    has_photo = photo is not None
    has_text = bool(ingredients_text.strip())

    if not has_photo and not has_text:
        st.info("📌 Commencez par prendre une photo de votre frigo ou en listant vos ingrédients ci-dessus.")

    # ── Bouton génération ──
    generate_btn = st.button("✨ Générer ma recette anti-gaspi !")

    if generate_btn:
        if not has_photo and not has_text:
            st.warning("⚠️ Veuillez fournir au moins une photo ou des ingrédients textuels.")
            st.stop()

        client = get_openai_client()

        image_b64 = None
        if has_photo:
            img_bytes = photo.getvalue()
            # Resize pour limiter les tokens vision
            img = Image.open(io.BytesIO(img_bytes))
            img.thumbnail((800, 800), Image.LANCZOS)
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=80)
            image_b64 = image_to_base64(buf.getvalue())

        with st.spinner("🧠 SmartChef analyse vos ingrédients et concocte la recette parfaite..."):
            try:
                recipe_data = call_openai(
                    client=client,
                    ingredients_text=ingredients_text,
                    goal=goal,
                    budget=budget,
                    image_b64=image_b64,
                )
                render_recipe(recipe_data)

            except json.JSONDecodeError:
                st.error("❌ Réponse inattendue de l'IA. Réessayez dans quelques secondes.")
            except openai.AuthenticationError:
                st.error("🔑 Clé API OpenAI invalide. Vérifiez vos secrets.")
            except openai.RateLimitError:
                st.error("⏳ Limite de quota OpenAI atteinte. Patientez un moment.")
            except Exception as e:
                st.error(f"❌ Une erreur est survenue : {e}")

    # ── Premium banner (fixed footer) ──
    st.markdown(PREMIUM_BANNER, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
