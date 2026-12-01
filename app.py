import streamlit as st

st.set_page_config(
    page_title="След на холодном полу — VN Prototype",
    page_icon="🕵️",
    layout="centered",
)


def init_state():
    defaults = {
        "scene": "intro",
        "crisis": 0,       # Растёт при тяжести кризиса и самобичевании
        "acceptance": 0,   # Растёт при честном принятии себя и дара
        "clues": 0,        # Собранные зацепки
        "vision_mode": False,
        "history": [],
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def go_to(next_scene: str, crisis_delta: int = 0, acc_delta: int = 0, clue_delta: int = 0, vision: bool = False):
    st.session_state.history.append(st.session_state.scene)
    st.session_state.crisis += crisis_delta
    st.session_state.acceptance += acc_delta
    st.session_state.clues += clue_delta
    st.session_state.vision_mode = vision
    st.session_state.scene = next_scene
    st.rerun()


def reset_game():
    for key in ["scene", "crisis", "acceptance", "clues", "vision_mode", "history"]:
        if key in st.session_state:
            del st.session_state[key]
    init_state()
    st.rerun()


def apply_atmosphere_css(vision_mode: bool):
    if vision_mode:
        bg_grad = "linear-gradient(180deg, #071b1c 0%, #0d2b2a 55%, #040909 100%)"
        border_col = "#22d3ee"
        accent_col = "#67e8f9"
    else:
        bg_grad = "linear-gradient(180deg, #050a0a 0%, #091514 60%, #030505 100%)"
        border_col = "#134e4a"
        accent_col = "#5eead4"

    st.markdown(
        f"""
        <style>
        .stApp {{
            background: {bg_grad};
            color: #e2e8f0;
        }}
        .vn-box {{
            background: rgba(4, 12, 12, 0.88);
            border: 1px solid {border_col};
            border-radius: 10px;
            padding: 20px 22px;
            margin: 14px 0 18px 0;
            box-shadow: 0 0 28px rgba(13, 148, 136, 0.14);
        }}
        .vn-speaker {{
            color: {accent_col};
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            font-size: 0.85rem;
            margin-bottom: 6px;
        }}
        .vn-narration {{
            color: #cbd5e1;
            font-style: italic;
            margin-bottom: 12px;
            line-height: 1.55;
        }}
        .vn-dialogue {{
            color: #f8fafc;
            font-size: 1.05rem;
            line-height: 1.65;
        }}
        .vn-tag {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.75rem;
            background: rgba(20, 184, 166, 0.15);
            color: {accent_col};
            border: 1px solid {border_col};
            margin-bottom: 10px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_scene_card(tag: str, narration: str, speaker: str, dialogue: str, image_path: str | None = None):
    st.markdown(f'<div class="vn-tag">{tag}</div>', unsafe_allow_html=True)
    if image_path:
        try:
            st.image(image_path, use_container_width=True)
        except Exception:
            st.caption(f"[Ассет не найден: {image_path} — работает текстовый/атмосферный режим]")
    st.markdown(
        f"""
        <div class="vn-box">
            <div class="vn-narration">{narration}</div>
            <div class="vn-speaker">{speaker}</div>
            <div class="vn-dialogue">«{dialogue}»</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


init_state()
apply_atmosphere_css(st.session_state.vision_mode)

with st.sidebar:
    st.markdown("### Состояние расследования")
    st.write(f"**Сцена:** `{st.session_state.scene}`")
    st.write(f"**Улики:** {st.session_state.clues}")
    st.write(f"**Кризис:** {st.session_state.crisis}")
    st.write(f"**Принятие себя:** {st.session_state.acceptance}")
    st.divider()
    if st.button("Начать заново", use_container_width=True):
        reset_game()

scene = st.session_state.scene

if scene == "intro":
    render_scene_card(
        tag="СЦЕНА 1 · НОЧНОЙ ОТДЕЛ",
        narration=(
            "Холодный зелёный свет режет тёмную комнату через жалюзи. "
            "На столе — отчёт о пропаже: тело исчезло без следа, остались только стопы и короткая записка: «Это лишь начало»."
        ),
        speaker="Глава отдела",
        dialogue="Ты давно ушёл в тень, но этот почерк снова вытаскивает нас в грязь. Поможешь — или оставишь их исчезать дальше?",
        image_path="assets/bg_room.jpg",
    )
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Согласиться ради людей, подавив внутренний стыд", use_container_width=True):
            go_to("crime_scene", crisis_delta=1, acc_delta=0, clue_delta=1, vision=False)
    with col2:
        if st.button("Принять вызов честно, не прячась от собственной природы", use_container_width=True):
            go_to("crime_scene", crisis_delta=0, acc_delta=2, clue_delta=1, vision=False)

elif scene == "crime_scene":
    render_scene_card(
        tag="СЦЕНА 2 · УЛИКА НА ПОЛУ",
        narration=(
            "В тусклом свете лежат две аккуратно оставленные стопы. "
            "Рядом — подруга жертвы с пустым взглядом и судмедэксперт, перебирающий холодные факты. "
            "Внутри у детектива сплетаются тошнотворный дар и запретный, стыдливый фетиш."
        ),
        speaker="Детектив (про себя)",
        dialogue="Один вдох — и я почувствую чужой страх. Прикосновение покажет больше, но цена снова окажется слишком высокой...",
        image_path="assets/detective.png",
    )
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Ограничиться запахом — удержать дистанцию и стыд", use_container_width=True):
            go_to("vision_flashback", crisis_delta=2, acc_delta=0, clue_delta=1, vision=True)
    with col2:
        if st.button("Пойти глубже и принять видение без самобичевания", use_container_width=True):
            go_to("vision_flashback", crisis_delta=0, acc_delta=2, clue_delta=2, vision=True)

elif scene == "vision_flashback":
    render_scene_card(
        tag="ВИДЕНИЕ · ФЛЕШБЕК",
        narration=(
            "Пространство искажается. Холодный свет бьёт в глаза: сырой подвал, чужие шаги, "
            "одержимость убийцы «очистить путь» и отвращение к самому факту следов на земле."
        ),
        speaker="Фрагмент памяти",
        dialogue="«Они идут не туда. Оставляют грязный след... Если отрезать путь, остальное больше не сдвинется с места».",
    )
    if st.button("Выйти из видения и отправиться на перехват", use_container_width=True):
        go_to("confrontation", vision=False)

elif scene == "confrontation":
    render_scene_card(
        tag="СЦЕНА 3 · СХВАТКА",
        narration=(
            "Убийца стоит напротив — холодный, методичный, с брезгливым презрением к тому, что сам оставляет после каждой расправы. "
            "Рядом — ещё одна жертва, пока ещё живая."
        ),
        speaker="Убийца",
        dialogue="Ты ищешь смысл там, где осталась только грязь. Зачем тебе эта слабость?",
    )

    is_acceptance_path = st.session_state.acceptance >= st.session_state.crisis
    next_ending = "ending_acceptance" if is_acceptance_path else "ending_cost"

    if st.button("Вступить в решающее столкновение", use_container_width=True):
        go_to(next_ending, vision=False)

elif scene == "ending_cost":
    render_scene_card(
        tag="КОНЦОВКА I · ЦЕНА ВЗГЛЯДА",
        narration=(
            "Убийца остановлен, очередная жертва спасена, а дело закрыто. "
            "Но пережитые видения, экзистенциальный кризис и тяжёлый стыд оставляют внутри холодную пустоту."
        ),
        speaker="Детектив",
        dialogue="Я вытащил их из темноты... но сам так и остался в ней один.",
    )
    st.info("Финал «Цена взгляда»: мрачная развязка с акцентом на внутреннем истощении героя.")

elif scene == "ending_acceptance":
    render_scene_card(
        tag="КОНЦОВКА II · ПРИНЯТИЕ",
        narration=(
            "Убийца обезврежен, тайна исчезновения тел раскрыта. "
            "Впервые за долгое время детектив не пытается стереть себя и свой стыд — он смотрит на мир трезво, без прежней ненависти к себе."
        ),
        speaker="Детектив",
        dialogue="Я больше не враг самому себе. Если этот путь и ведёт дальше — я пройду его открыто.",
    )
    st.success("Финал «Принятие»: переломная развязка, где герой принимает свою природу и получает шанс на новый старт.")
