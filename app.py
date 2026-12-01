import math
import os
import streamlit as st
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

st.set_page_config(
    page_title="След на холодном полу — Детектив",
    page_icon="🕵️",
    layout="centered",
)

REF_PATH = "assets/detective_ref.jpg"


def init_state():
    defaults = {
        "scene": "intro",
        "crisis": 0,
        "acceptance": 0,
        "clues": 0,
        "vision_mode": False,
        "pixel_size": 1,   # 1 = точный попиксельный рендер, 2/3 = более грубый пиксель-арт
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
    for key in ["scene", "crisis", "acceptance", "clues", "vision_mode", "pixel_size", "history"]:
        if key in st.session_state:
            del st.session_state[key]
    init_state()
    st.rerun()


def build_fallback_face(w: int, h: int) -> np.ndarray:
    """Резервный портрет, если файл assets/detective_ref.jpg ещё не загружен в репозиторий."""
    img = Image.new("RGB", (w, h), (18, 22, 24))
    draw = ImageDraw.Draw(img)

    # Тёмный фон с лёгким градиентом
    for y in range(h):
        shade = int(12 + 16 * (y / max(1, h - 1)))
        draw.line([(0, y), (w, y)], fill=(shade, shade + 6, shade + 8))

    # Плечи и основание шеи
    draw.ellipse([int(w * 0.12), int(h * 0.72), int(w * 0.88), int(h * 1.15)], fill=(75, 58, 52))
    draw.rectangle([int(w * 0.36), int(h * 0.56), int(w * 0.64), int(h * 0.80)], fill=(125, 92, 82))

    # Овал лица и черты (пропорции близкие к референсу)
    draw.ellipse([int(w * 0.27), int(h * 0.22), int(w * 0.73), int(h * 0.72)], fill=(156, 114, 100))
    # Тёмные волосы и чёлка
    draw.pieslice([int(w * 0.20), int(h * 0.08), int(w * 0.80), int(h * 0.52)], 180, 360, fill=(16, 16, 18))
    draw.polygon(
        [
            (int(w * 0.24), int(h * 0.36)),
            (int(w * 0.33), int(h * 0.20)),
            (int(w * 0.45), int(h * 0.37)),
            (int(w * 0.55), int(h * 0.22)),
            (int(w * 0.68), int(h * 0.38)),
            (int(w * 0.76), int(h * 0.34)),
            (int(w * 0.74), int(h * 0.16)),
            (int(w * 0.26), int(h * 0.16)),
        ],
        fill=(14, 14, 16),
    )
    # Брови, глаза, нос, губы
    draw.line([(int(w * 0.35), int(h * 0.39)), (int(w * 0.45), int(h * 0.38))], fill=(35, 28, 26), width=3)
    draw.line([(int(w * 0.55), int(h * 0.38)), (int(w * 0.65), int(h * 0.39))], fill=(35, 28, 26), width=3)
    draw.ellipse([int(w * 0.37), int(h * 0.42), int(w * 0.44), int(h * 0.46)], fill=(24, 20, 20))
    draw.ellipse([int(w * 0.56), int(h * 0.42), int(w * 0.63), int(h * 0.46)], fill=(24, 20, 20))
    draw.line([(int(w * 0.50), int(h * 0.43)), (int(w * 0.48), int(h * 0.54)), (int(w * 0.53), int(h * 0.55))], fill=(118, 80, 68), width=3)
    draw.line([(int(w * 0.44), int(h * 0.61)), (int(w * 0.56), int(h * 0.61))], fill=(108, 62, 60), width=4)

    img = img.filter(ImageFilter.GaussianBlur(radius=1.4))
    return np.asarray(img, dtype=np.float32)


def render_detective_pixels(
    target_w: int = 360,
    target_h: int = 460,
    vision: bool = False,
    pixel_size: int = 1,
) -> Image.Image:
    """
    Попиксельно перестраивает лицо главного героя по референсу в холодной
    изумрудно-бирюзовой нуар-эстетике с глубокими тенями и световыми акцентами.
    """
    if os.path.exists(REF_PATH):
        raw = Image.open(REF_PATH).convert("RGB")
        # Кадрируем ближе к лицу и верхней части плеч
        rw, rh = raw.size
        crop_box = (int(rw * 0.08), int(rh * 0.06), int(rw * 0.92), int(rh * 0.92))
        cropped = raw.crop(crop_box).resize((target_w, target_h), Image.Resampling.LANCZOS)
        src = np.asarray(cropped, dtype=np.float32)
    else:
        src = build_fallback_face(target_w, target_h)

    # Яркость каждого пикселя (0..1)
    lum = (0.299 * src[:, :, 0] + 0.587 * src[:, :, 1] + 0.114 * src[:, :, 2]) / 255.0

    # Координатная сетка для виньетки и бокового нуар-света
    yy, xx = np.mgrid[0:target_h, 0:target_w].astype(np.float32)
    nx = (xx / max(1, target_w - 1)) * 2.0 - 1.0
    ny = (yy / max(1, target_h - 1)) * 2.0 - 1.0
    dist = np.sqrt(nx * nx * 0.85 + ny * ny * 0.95)
    vignette = np.clip(1.0 - (dist ** 1.85) * 0.62, 0.14, 1.0)

    # Холодный направленный свет слева/сверху (в духе референсов)
    side_light = np.clip(1.0 - 0.45 * (nx + 0.65) ** 2 - 0.25 * (ny + 0.25) ** 2, 0.35, 1.15)

    # Контрастная кривая для «болезненного» нуарного объёма
    shaped = np.clip((lum - 0.12) * (1.42 if vision else 1.25) + 0.08, 0.0, 1.0)
    shaped = (shaped ** 1.15) * vignette * side_light

    # Попиксельный перевод в холодный изумрудно-бирюзовый диапазон
    r_ch = shaped * (26.0 if vision else 14.0)
    g_ch = shaped * (225.0 if vision else 198.0) + (1.0 - shaped) * 6.0
    b_ch = shaped * (238.0 if vision else 192.0) + (1.0 - shaped) * 9.0

    # Лёгкая горизонтальная «аналоговая» микро-строчность на уровне пикселей
    scanline = 0.94 + 0.06 * np.sin(yy * 1.35 + (1.7 if vision else 0.0))
    r_ch *= scanline
    g_ch *= scanline
    b_ch *= scanline

    # В режиме видения добавляем сдвиг каналов и тонкий шум
    if vision:
        shift = 4
        r_shifted = np.zeros_like(r_ch)
        b_shifted = np.zeros_like(b_ch)
        r_shifted[:, shift:] = r_ch[:, :-shift]
        b_shifted[:, :-shift] = b_ch[:, shift:]
        r_ch = r_shifted
        b_ch = b_shifted

        rng = np.random.default_rng(108)
        noise = rng.normal(0.0, 7.0, size=(target_h, target_w))
        r_ch = np.clip(r_ch + noise * 0.4, 0, 255)
        g_ch = np.clip(g_ch + noise, 0, 255)
        b_ch = np.clip(b_ch + noise, 0, 255)

    out = np.stack(
        [
            np.clip(r_ch, 0, 255).astype(np.uint8),
            np.clip(g_ch, 0, 255).astype(np.uint8),
            np.clip(b_ch, 0, 255).astype(np.uint8),
        ],
        axis=-1,
    )
    img = Image.fromarray(out, mode="RGB")

    # Опциональная пикселизация (увеличение размера пикселя без размытия)
    if pixel_size > 1:
        small_w = max(32, target_w // pixel_size)
        small_h = max(32, target_h // pixel_size)
        img = img.resize((small_w, small_h), Image.Resampling.BILINEAR).resize(
            (target_w, target_h), Image.Resampling.NEAREST
        )

    return img


def apply_atmosphere_css(vision_mode: bool):
    if vision_mode:
        bg_grad = "linear-gradient(180deg, #041819 0%, #092827 55%, #020707 100%)"
        border_col = "#22d3ee"
        accent_col = "#67e8f9"
    else:
        bg_grad = "linear-gradient(180deg, #030707 0%, #061110 60%, #020303 100%)"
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
            background: rgba(3, 10, 10, 0.92);
            border: 1px solid {border_col};
            border-radius: 10px;
            padding: 18px 20px;
            margin: 10px 0 16px 0;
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
    narration: str,
    speaker: str,
    dialogue: str,
    show_detective: bool = True,
    vision: bool = False,
):
    st.markdown(f'<div class="vn-tag">{tag}</div>', unsafe_allow_html=True)

    if show_detective:
        p_col, t_col = st.columns([1.15, 2.2])
        with p_col:
            portrait = render_detective_pixels(
                target_w=360,
                target_h=460,
                vision=vision,
                pixel_size=st.session_state.pixel_size,
            )
            st.image(portrait, caption="Детектив · попиксельный рендер", use_container_width=True)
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
    st.session_state.pixel_size = st.select_slider(
        "Размер пикселя персонажа",
        options=[1, 2, 3, 4],
        value=st.session_state.pixel_size,
    )
    if st.button("Начать заново", use_container_width=True):
        reset_game()

scene = st.session_state.scene

if scene == "intro":
    render_scene_card(
        tag="СЦЕНА 1 · НОЧНОЙ ОТДЕЛ",
        narration=(
            "Холодный зелёно-бирюзовый свет режет тёмную комнату. "
            "На столе — дело о пропаже: тело исчезло без следа, остались только стопы и записка: «Это лишь начало»."
        ),
        speaker="Глава отдела",
        dialogue="Ты давно ушёл в тень, но этот почерк снова вытаскивает нас в грязь. Поможешь — или оставишь их исчезать дальше?",
        show_detective=True,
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
        narration=(
            "В полутьме лежат две аккуратно оставленные стопы. "
            "Рядом — подруга жертвы и судмедэксперт. Внутри сплетаются тяжёлый дар и стыдливый тайный фетиш."
        ),
        speaker="Детектив (про себя)",
        dialogue="Один вдох — и я почувствую чужой страх. Прикосновение покажет больше, но цена снова окажется слишком высокой...",
        show_detective=True,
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
        narration=(
            "Холодный свет бьёт в глаза, каналы расходятся. "
            "Перед глазами — чужая паника и ненависть убийцы к самому факту следов на земле."
        ),
        speaker="Детектив (в видении)",
        dialogue="«Они идут не туда. Оставляют грязный след... Если отрезать путь, остальное больше не сдвинется с места».",
        show_detective=True,
        vision=True,
    )
    if st.button("Выйти из видения и отправиться на перехват", use_container_width=True):
        go_to("confrontation", vision=False)

elif scene == "confrontation":
    render_scene_card(
        tag="СЦЕНА 3 · СХВАТКА",
        narration=(
            "Убийца стоит напротив — холодный, методичный, с брезгливым презрением к стопам. "
            "Рядом — ещё одна потенциальная жертва."
        ),
        speaker="Убийца",
        dialogue="Ты ищешь смысл там, где осталась только грязь. Зачем тебе эта слабость?",
        show_detective=True,
        vision=False,
    )

    is_acceptance_path = st.session_state.acceptance >= st.session_state.crisis
    next_ending = "ending_acceptance" if is_acceptance_path else "ending_cost"

    if st.button("Вступить в решающее столкновение", use_container_width=True):
        go_to(next_ending, vision=False)

elif scene == "ending_cost":
    render_scene_card(
        tag="КОНЦОВКА I · ЦЕНА ВЗГЛЯДА",
        narration=(
            "Убийца остановлен, жертва спасена, но пережитые видения, кризис и стыд оставляют внутри холодную пустоту."
        ),
        speaker="Детектив",
        dialogue="Я вытащил их из темноты... но сам так и остался в ней один.",
        show_detective=True,
        vision=False,
    )
    st.info("Финал «Цена взгляда»: мрачная развязка с акцентом на внутреннем истощении героя.")

elif scene == "ending_acceptance":
    render_scene_card(
        tag="КОНЦОВКА II · ПРИНЯТИЕ",
        narration=(
            "Убийца обезврежен, тайна раскрыта. Впервые детектив смотрит на себя без прежней ненависти и стыда."
        ),
        speaker="Детектив",
        dialogue="Я больше не враг самому себе. Если этот путь и ведёт дальше — я пройду его открыто.",
        show_detective=True,
        vision=True,
    )
    st.success("Финал «Принятие»: переломная развязка, где герой принимает свою природу и получает шанс на новый старт.")
