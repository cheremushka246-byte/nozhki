import io
import math
import random
import streamlit as st
from PIL import Image, ImageDraw, ImageFilter

st.set_page_config(
    page_title="След на холодном полу — VN Prototype",
    page_icon="🕵️",
    layout="centered",
)


def init_state():
    defaults = {
        "scene": "intro",
        "crisis": 0,
        "acceptance": 0,
        "clues": 0,
        "vision_mode": False,
        "history": [],
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def go_to(
    next_scene: str,
    crisis_delta: int = 0,
    acc_delta: int = 0,
    clue_delta: int = 0,
    vision: bool = False,
):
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


def add_grain_and_vignette(img: Image.Image, vision: bool = False, seed: int = 42) -> Image.Image:
    w, h = img.size
    rng = random.Random(seed)
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Лёгкое плёночное / аналоговое зерно
    step = 4 if vision else 6
    max_alpha = 38 if vision else 22
    for y in range(0, h, step):
        for x in range(0, w, step):
            if rng.random() < 0.45:
                val = rng.randint(15, 75)
                a = rng.randint(6, max_alpha)
                draw.rectangle([x, y, x + step, y + step], fill=(val, val + 25, val + 22, a))

    # Тёмная виньетка по краям
    cx, cy = w / 2.0, h / 2.0
    max_dist = math.hypot(cx, cy)
    for r_step in range(8, 0, -1):
        frac = r_step / 8.0
        alpha = int(195 * (frac ** 1.7))
        pad_x = int(cx * (1.0 - frac * 0.72))
        pad_y = int(cy * (1.0 - frac * 0.72))
        draw.ellipse([pad_x, pad_y, w - pad_x, h - pad_y], outline=(2, 6, 6, alpha), width=28)

    result = Image.alpha_composite(img.convert("RGBA"), overlay)

    # В режиме видения добавляем лёгкий сдвиг канала (эффект флешбека)
    if vision:
        r, g, b, a = result.split()
        r_shifted = Image.new("L", (w, h), 0)
        r_shifted.paste(r, (4, 0))
        b_shifted = Image.new("L", (w, h), 0)
        b_shifted.paste(b, (-4, 1))
        result = Image.merge("RGBA", (r_shifted, g, b_shifted, a))

    return result.convert("RGB")


def generate_visual(kind: str, vision: bool = False) -> Image.Image:
    w, h = 960, 460
    img = Image.new("RGB", (w, h), (3, 9, 9))
    draw = ImageDraw.Draw(img)

    # Базовый холодный нуарный градиент (из референсов: глубокий чёрный + изумрудно-бирюзовый)
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(3 + 6 * (1 - t))
        g = int(14 + 26 * math.sin(t * math.pi * 0.85))
        b = int(16 + 30 * math.sin(t * math.pi * 0.85))
        draw.line([(0, y), (w, y)], fill=(r, g, b))

    light_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ldraw = ImageDraw.Draw(light_layer)

    if kind == "room":
        # Комната с дверью, шкафом и резкими полосами света сквозь жалюзи
        draw.rectangle([380, 95, 560, 395], outline=(22, 78, 74), width=3)
        draw.rectangle([110, 210, 265, 395], fill=(6, 18, 18), outline=(18, 60, 58), width=2)
        # Полосы света от жалюзи справа
        for i in range(7):
            y0 = 115 + i * 28
            poly = [(860, y0), (860, y0 + 13), (430, y0 + 58), (430, y0 + 38)]
            ldraw.polygon(poly, fill=(56, 224, 212, 46 if not vision else 78))
        light_layer = light_layer.filter(ImageFilter.GaussianBlur(radius=7))

    elif kind == "crime":
        # Мрачный пол и холодный луч на улику внизу кадра
        draw.polygon([(0, 330), (960, 330), (960, 460), (0, 460)], fill=(4, 11, 11))
        ldraw.polygon([(480, 0), (310, 460), (650, 460)], fill=(45, 212, 191, 44))
        light_layer = light_layer.filter(ImageFilter.GaussianBlur(radius=14))
        # Стилизованный контур пары стоп в свете
        draw.ellipse([435, 372, 472, 418], fill=(15, 52, 50), outline=(94, 234, 212), width=2)
        draw.ellipse([488, 376, 525, 422], fill=(15, 52, 50), outline=(94, 234, 212), width=2)

    elif kind == "vision":
        # Тревожный флешбек: резкие вертикальные полосы и холодное свечение
        for x in range(120, 840, 95):
            ldraw.rectangle([x, 0, x + 26, h], fill=(34, 211, 238, 34))
        ldraw.ellipse([240, 50, 720, 410], fill=(13, 148, 136, 48))
        light_layer = light_layer.filter(ImageFilter.GaussianBlur(radius=12))

    elif kind == "confrontation":
        # Противостояние в темноте: два силуэта по краям и холодный контровой свет
        ldraw.ellipse([60, 40, 360, 420], fill=(20, 184, 166, 36))
        ldraw.ellipse([600, 40, 900, 420], fill=(56, 189, 248, 36))
        light_layer = light_layer.filter(ImageFilter.GaussianBlur(radius=16))
        # Силуэт детектива слева
        draw.ellipse([165, 125, 245, 215], fill=(8, 22, 22), outline=(45, 212, 191), width=2)
        draw.polygon([(120, 460), (145, 235), (265, 235), (290, 460)], fill=(6, 16, 16), outline=(20, 110, 105))
        # Силуэт убийцы справа
        draw.ellipse([715, 120, 795, 210], fill=(8, 20, 24), outline=(103, 232, 249), width=2)
        draw.polygon([(670, 460), (695, 230), (815, 230), (840, 460)], fill=(5, 14, 18), outline=(22, 95, 115))

    elif kind == "ending_cost":
        ldraw.ellipse([320, 90, 640, 370], fill=(15, 118, 110, 35))
        light_layer = light_layer.filter(ImageFilter.GaussianBlur(radius=18))

    elif kind == "ending_acceptance":
        ldraw.ellipse([280, 70, 680, 390], fill=(45, 212, 191, 55))
        light_layer = light_layer.filter(ImageFilter.GaussianBlur(radius=16))

    img = Image.alpha_composite(img.convert("RGBA"), light_layer).convert("RGB")
    return add_grain_and_vignette(img, vision=vision, seed=abs(hash(kind)) % 10000)


def generate_detective_portrait(vision: bool = False) -> Image.Image:
    """Портрет-силуэт детектива в холодном нуарном свете."""
    w, h = 280, 340
    img = Image.new("RGB", (w, h), (3, 8, 9))
    draw = ImageDraw.Draw(img)

    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse([25, 30, 255, 310], fill=(34, 211, 238, 65 if vision else 42))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=14))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    draw = ImageDraw.Draw(img)

    # Плечи и воротник
    draw.polygon([(35, 340), (65, 235), (215, 235), (245, 340)], fill=(7, 18, 19), outline=(45, 212, 191))
    # Лицо и тёмные растрёпанные волосы
    draw.ellipse([92, 82, 188, 205], fill=(14, 38, 40), outline=(103, 232, 249), width=2)
    draw.polygon([(82, 125), (95, 58), (145, 48), (192, 65), (198, 122), (175, 95), (132, 102), (102, 96)], fill=(5, 11, 12))
    # Усталые глаза в полутьме
    draw.line([(112, 142), (132, 144)], fill=(204, 251, 241), width=2)
    draw.line([(148, 144), (168, 142)], fill=(204, 251, 241), width=2)

    return add_grain_and_vignette(img, vision=vision, seed=777)


def apply_atmosphere_css(vision_mode: bool):
    if vision_mode:
        bg_grad = "linear-gradient(180deg, #05191a 0%, #0a2928 55%, #030808 100%)"
        border_col = "#22d3ee"
        accent_col = "#67e8f9"
    else:
        bg_grad = "linear-gradient(180deg, #040808 0%, #071211 60%, #020404 100%)"
        border_col = "#0f766e"
        accent_col = "#5eead4"

    st.markdown(
        f"""
        <style>
        .stApp {{
            background: {bg_grad};
            color: #e2e8f0;
        }}
        .vn-box {{
            background: rgba(3, 10, 10, 0.90);
            border: 1px solid {border_col};
            border-radius: 10px;
            padding: 18px 20px;
            margin: 12px 0 16px 0;
            box-shadow: 0 0 26px rgba(20, 184, 166, 0.16);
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
            margin-bottom: 10px;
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
            background: rgba(20, 184, 166, 0.14);
            color: {accent_col};
            border: 1px solid {border_col};
            margin-bottom: 8px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_scene_card(
    tag: str,
    visual_kind: str,
    narration: str,
    speaker: str,
    dialogue: str,
    show_portrait: bool = False,
    vision: bool = False,
):
    st.markdown(f'<div class="vn-tag">{tag}</div>', unsafe_allow_html=True)
    bg_img = generate_visual(visual_kind, vision=vision)
    st.image(bg_img, use_container_width=True)

    if show_portrait:
        p_col, t_col = st.columns([1, 3])
        with p_col:
            st.image(generate_detective_portrait(vision=vision), caption="Детектив", use_container_width=True)
        with t_col:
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
    else:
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
        visual_kind="room",
        narration=(
            "Холодный зелёно-бирюзовый свет режет тёмную комнату через жалюзи. "
            "На столе — отчёт о пропаже: тело исчезло без следа, остались только стопы и записка: «Это лишь начало»."
        ),
        speaker="Глава отдела",
        dialogue="Ты давно ушёл в тень, но этот почерк снова вытаскивает нас в грязь. Поможешь — или оставишь их исчезать дальше?",
        show_portrait=True,
        vision=False,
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
        visual_kind="crime",
        narration=(
            "В узком холодном луче света лежат две аккуратно оставленные стопы. "
            "Рядом — подруга жертвы и судмедэксперт. Внутри сплетаются тяжёлый дар и стыдливый тайный фетиш."
        ),
        speaker="Детектив (про себя)",
        dialogue="Один вдох — и я почувствую чужой страх. Прикосновение покажет больше, но цена снова окажется слишком высокой...",
        show_portrait=True,
        vision=False,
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
        visual_kind="vision",
        narration=(
            "Экран дёргается от холодных бликов и лёгкого сдвига каналов. "
            "Перед глазами — чужая паника и ненависть убийцы к самому факту следов на земле."
        ),
        speaker="Фрагмент памяти",
        dialogue="«Они идут не туда. Оставляют грязный след... Если отрезать путь, остальное больше не сдвинется с места».",
        show_portrait=False,
        vision=True,
    )
    if st.button("Выйти из видения и отправиться на перехват", use_container_width=True):
        go_to("confrontation", vision=False)

elif scene == "confrontation":
    render_scene_card(
        tag="СЦЕНА 3 · СХВАТКА",
        visual_kind="confrontation",
        narration=(
            "Два силуэта в холодной полутьме. Маньяк презирает стопы и оставляет их как разрыв пути, "
            "а рядом — ещё одна потенциальная жертва."
        ),
        speaker="Убийца",
        dialogue="Ты ищешь смысл там, где осталась только грязь. Зачем тебе эта слабость?",
        show_portrait=False,
        vision=False,
    )

    is_acceptance_path = st.session_state.acceptance >= st.session_state.crisis
    next_ending = "ending_acceptance" if is_acceptance_path else "ending_cost"

    if st.button("Вступить в решающее столкновение", use_container_width=True):
        go_to(next_ending, vision=False)

elif scene == "ending_cost":
    render_scene_card(
        tag="КОНЦОВКА I · ЦЕНА ВЗГЛЯДА",
        visual_kind="ending_cost",
        narration=(
            "Убийца остановлен, жертва спасена, но пережитые видения, кризис и стыд оставляют внутри холодную пустоту."
        ),
        speaker="Детектив",
        dialogue="Я вытащил их из темноты... но сам так и остался в ней один.",
        show_portrait=True,
        vision=False,
    )
    st.info("Финал «Цена взгляда»: мрачная развязка с акцентом на внутреннем истощении героя.")

elif scene == "ending_acceptance":
    render_scene_card(
        tag="КОНЦОВКА II · ПРИНЯТИЕ",
        visual_kind="ending_acceptance",
        narration=(
            "Убийца обезврежен, тайна раскрыта. Впервые детектив смотрит на себя без прежней ненависти и стыда."
        ),
        speaker="Детектив",
        dialogue="Я больше не враг самому себе. Если этот путь и ведёт дальше — я пройду его открыто.",
        show_portrait=True,
        vision=True,
    )
    st.success("Финал «Принятие»: переломная развязка, где герой принимает свою природу и получает шанс на новый старт.")
