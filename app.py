import streamlit as st
from dotenv import load_dotenv
import os
import re
import base64
from pathlib import Path

load_dotenv()

from openai import OpenAI

from database import (
    create_database,
    save_complaint,
    save_order
)

from instructions import INSTRUCTIONS

# =========================================================
# CONFIGURATION
# =========================================================


st.set_page_config(
    page_title="Kays Kitchen",
    page_icon="🍗",
    layout="centered",
    initial_sidebar_state="collapsed"
)


# =========================================================
# DATABASE
# =========================================================

create_database()


# =========================================================
# LOAD ENVIRONMENT
# =========================================================

load_dotenv()


# =========================================================
# OPENAI API KEY
# =========================================================

api_key = None


# Prioritas 1: Streamlit Secrets
try:

    api_key = st.secrets["OPENAI_API_KEY"]

except Exception:

    pass


# Prioritas 2: .env / environment
if not api_key:

    api_key = os.getenv(
        "OPENAI_API_KEY"
    )


# Jika API key tidak ditemukan
if not api_key:

    st.error(
        "⚠️ OpenAI API Key tidak ditemukan. "
        "Silakan periksa Secrets atau file .env."
    )

    st.stop()


# =========================================================
# OPENAI CLIENT
# =========================================================

client = OpenAI(
    api_key=api_key
)


# =========================================================
# CUSTOM CSS
# =========================================================


st.html("""
<style>
:root {
    color-scheme: light;
    --olive: #71845A;
    --olive-dark: #53683E;
    --olive-soft: #F1F4EA;
    --olive-pale: #F8FAF5;
    --ink: #252A24;
    --muted: #858B80;
    --line: #E9EDE5;
    --surface: #FFFFFF;
}

.stApp {
    background: #FAFBF9;
    color: var(--ink);
}

#MainMenu, header, footer {
    visibility: hidden;
}

.block-container {
    max-width: 760px;
    padding: 2rem 1.4rem 7rem;
}

/* HEADER */

.kays-header {
    margin-bottom: 28px;
}

.kays-brand {
    display: flex;
    align-items: center;
    gap: 14px;
}

.kays-logo {
    width: 58px;
    height: 58px;
    flex: 0 0 58px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--olive);
    color: white;
    font-size: 28px;
    border-radius: 17px;
    box-shadow: 0 5px 12px rgba(83,104,62,.15);
}

.kays-title {
    font-size: 29px;
    font-weight: 750;
    color: var(--ink);
    line-height: 1.1;
}

.kays-subtitle {
    margin-top: 5px;
    font-size: 13px;
    color: var(--muted);
}

.kays-status {
    margin-top: 9px;
    display: inline-flex;
    align-items: center;
    gap: 7px;
    color: var(--olive-dark);
    font-size: 12px;
    font-weight: 650;
}

.status-dot {
    width: 8px;
    height: 8px;
    background: #75A65A;
    border-radius: 50%;
}

/* BRAND BANNER */



.brand-banner {
    position: relative;
    isolation: isolate;
    overflow: hidden;

    display: flex;
    align-items: center;
    justify-content: space-between;

    min-height: 185px;
    padding: 26px 30px;
    margin-bottom: 24px;

    border-radius: 22px;

    background:
        radial-gradient(
            circle at 22% 5%,
            rgba(220, 239, 150, .55),
            transparent 32%
        ),
        radial-gradient(
            ellipse at 80% 85%,
            rgba(143, 180, 73, .28),
            transparent 42%
        ),
        linear-gradient(
            120deg,
            #789447,
            #506D32 55%,
            #344F26
        );

    box-shadow:
        0 14px 30px rgba(52, 79, 38, .18),
        inset 0 1px 0 rgba(255,255,255,.22);

    color: white;
}

/* GOLDEN SPOTLIGHT */
.brand-banner::before {
    content: "";
    position: absolute;
    z-index: 0;

    width: 270px;
    height: 270px;

    top: -180px;
    left: 5%;

    background: rgba(255, 244, 175, .48);
    border-radius: 50%;
    filter: blur(65px);
}

/* DECORATIVE BOTTOM WAVE */
.brand-banner::after {
    content: "";
    position: absolute;
    z-index: 0;

    width: 120%;
    height: 75px;

    bottom: -45px;
    left: -10%;

    border-radius: 50% 50% 0 0;

    background: linear-gradient(
        90deg,
        rgba(190, 218, 112, .50),
        rgba(130, 164, 65, .24),
        rgba(27, 58, 25, .35)
    );

    transform: rotate(-3deg);
}

.banner-content {
    position: relative;
    z-index: 3;
    flex: 1;
}


.banner-brand {
    color: #20251B;
    font-size: 36px;
    font-weight: 800;
    line-height: 1.15;
    margin-bottom: 12px;
    letter-spacing: -0.6px;
    transform: translate(12px, 8px);
}

.banner-tagline {
    color: #20251B;
    font-size: 14px;
    font-weight: 650;
    opacity: 1;
    margin-left: 12px;
    transform: translateY(2px);
}


.banner-subtagline {
    color: #F2F4E8;
    font-size: 14px;
    font-weight: 500;
    opacity: .95;
}

.banner-product {
    width: 50%;
    max-height: 195px;
    object-fit: contain;

    position: relative;
    z-index: 3;

    flex-shrink: 0;
    transform: translateX(8px) scale(1.08);

    filter:
        drop-shadow(0 12px 15px rgba(0,0,0,.25))
        drop-shadow(0 0 18px rgba(220,239,150,.18));
}

/* BOTANICAL DECORATION */
.banner-leaf {
    position: absolute;
    z-index: 1;
    color: rgba(226, 239, 178, .65);
    font-size: 54px;
    line-height: 1;
    pointer-events: none;
}

.banner-leaf-left {
    top: 8px;
    left: 8px;
    transform: rotate(-35deg);
}

.banner-leaf-right {
    right: 8px;
    bottom: 5px;
    transform: rotate(135deg);
}

@media (max-width: 600px) {
    .brand-banner {
        min-height: 145px;
        padding: 18px;
        border-radius: 18px;
    }

    .banner-brand {
        font-size: 27px;
        transform: translate(5px, 5px);
    }

    .banner-tagline {
        font-size: 12px;
        margin: 12px 0 6px;
    }

    .banner-subtagline {
        font-size: 11px;
    }

    .banner-product {
        width: 45%;
        max-height: 130px;
        transform: translateX(4px) scale(1.03);
    }

    .banner-leaf {
        font-size: 35px;
    }
}


/* PREMIUM LEAF DECORATION */

.banner-leaf {
    position: absolute;
    z-index: 2;
    width: 65px;
    height: 65px;
    pointer-events: none;
}

.banner-leaf::before {
    content: "";
    position: absolute;
    inset: 8px;
    background: linear-gradient(
        135deg,
        #DCEBA5,
        #789D43 65%,
        #46652F
    );
    border-radius: 0 100% 0 100%;
    transform: rotate(-15deg);
    box-shadow: 0 4px 12px rgba(0,0,0,.16);
}

.banner-leaf::after {
    content: "";
    position: absolute;
    width: 42px;
    height: 1px;
    background: rgba(245,255,211,.75);
    top: 33px;
    left: 12px;
    transform: rotate(-42deg);
}

.leaf-left {
    top: 5px;
    left: 8px;
    transform: rotate(-15deg);
}

.leaf-left-two {
    top: 37px;
    left: 36px;
    transform: rotate(25deg) scale(.75);
}

.leaf-right {
    bottom: 5px;
    right: 12px;
    transform: rotate(155deg);
}

.leaf-right-two {
    bottom: 36px;
    right: 40px;
    transform: rotate(190deg) scale(.75);
}

/* STRONGER PRODUCT LIGHTING */

.banner-product {
    filter:
        drop-shadow(0 15px 18px rgba(0,0,0,.27))
        drop-shadow(0 0 22px rgba(215,239,151,.20));
}


/* OPERATIONAL INFORMATION */

.info-card {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: 8px 20px;
    margin-bottom: 18px;
    box-shadow: 0 4px 16px rgba(37,42,36,.035);
}

.info-row {
    display: grid;
    grid-template-columns: 40px minmax(0, 1fr) auto;
    align-items: center;
    gap: 12px;
    padding: 17px 2px;
    border-bottom: 1px solid var(--line);
}

.info-row:last-child {
    border-bottom: none;
}

.info-icon {
    width: 36px;
    height: 36px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--olive-soft);
    color: var(--olive-dark);
    border-radius: 11px;
    font-size: 18px;
}

.info-label {
    font-size: 13px;
    color: var(--muted);
}

.info-value {
    text-align: right;
    font-size: 13px;
    font-weight: 700;
    color: var(--ink);
}

/* BENEFITS */

.benefits-card {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    background: white;
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: 21px 10px;
    margin-bottom: 25px;
    box-shadow: 0 4px 16px rgba(37,42,36,.035);
}

.benefit-item {
    text-align: center;
    padding: 5px 7px;
    border-right: 1px solid var(--line);
}

.benefit-item:last-child {
    border-right: none;
}

.benefit-icon {
    font-size: 27px;
    color: var(--olive);
    margin-bottom: 8px;
}

.benefit-label {
    font-size: 12px;
    font-weight: 650;
    line-height: 1.4;
    color: var(--ink);
}

/* ORDER */

.order-card,
.order-form-card,
.order-success {
    width: 100%;
    box-sizing: border-box;
    background: white;
    border: 1px solid var(--line);
    border-radius: 17px;
    padding: 19px;
    margin: 15px 0;
    box-shadow: 0 4px 16px rgba(37,42,36,.035);
}

.order-title {
    color: var(--ink);
    font-size: 17px;
    font-weight: 750;
    margin-bottom: 5px;
}

.order-subtitle {
    color: var(--muted);
    font-size: 13px;
    line-height: 1.6;
}

.order-success {
    background: var(--olive-pale);
    border-color: #DFE8D5;
}

.order-success-title {
    color: var(--olive-dark);
    font-size: 18px;
    font-weight: 750;
    margin-bottom: 9px;
}

.order-success-text {
    color: var(--ink);
    font-size: 14px;
    line-height: 1.65;
}

/* BUTTONS */

div.stButton > button,
div[data-testid="stFormSubmitButton"] button {
    min-height: 45px;
    border-radius: 12px;
    font-weight: 650;
    border: 1px solid var(--olive);
    transition: .2s ease;
}

div.stButton > button[kind="primary"],
div[data-testid="stFormSubmitButton"] button[kind="primary"] {
    background: var(--olive);
    color: white;
}

div.stButton > button:hover,
div[data-testid="stFormSubmitButton"] button:hover {
    background: var(--olive-dark);
    color: white;
    border-color: var(--olive-dark);
}

/* CHAT */

.chat-title {
    color: var(--ink);
    font-size: 17px;
    font-weight: 750;
    margin: 25px 0 12px;
}

div[data-testid="stChatMessage"] {
    padding: 13px 15px;
    margin: 9px 0;
    border: 1px solid var(--line);
    border-radius: 16px;
    background: white;
}

div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
    color: var(--ink);
    line-height: 1.65;
}

div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: var(--olive-soft);
}

div[data-testid="stChatInput"] {
    bottom: 12px;
}

div[data-testid="stChatInput"] > div {
    border: 1px solid #DFE5D8;
    border-radius: 16px;
    background: white;
    box-shadow: 0 4px 16px rgba(37,42,36,.07);
}

div[data-testid="stChatInput"] textarea {
    color: var(--ink) !important;
}

div[data-testid="stChatInput"] textarea::placeholder {
    color: #92998E !important;
}

/* FORM */

div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input,
div[data-testid="stTextArea"] textarea {
    border-radius: 11px;
}

/* FOOTER */

.kays-footer {
    margin-top: 28px;
    padding: 17px;
    text-align: center;
    color: var(--muted);
}

.footer-main {
    color: var(--ink);
    font-size: 13px;
    font-weight: 650;
    margin-bottom: 6px;
}

.footer-copy {
    font-size: 12px;
    color: #92998E;
}

/* MOBILE */

@media (max-width: 600px) {

    .block-container {
        padding: 1.3rem 1rem 6rem;
    }

    .kays-logo {
        width: 49px;
        height: 49px;
        flex-basis: 49px;
        font-size: 24px;
        border-radius: 14px;
    }

    .kays-title {
        font-size: 26px;
    }

    .kays-subtitle {
        font-size: 12px;
    }

    .brand-banner {
        min-height: 125px;
        padding: 18px;
        border-radius: 16px;
    }

    .banner-brand {
        font-size: 23px;
    }

    .banner-tagline {
        font-size: 13px;
    }

    .banner-subtagline {
        font-size: 11px;
    }

    .banner-food {
        font-size: 48px;
    }

    .info-card {
        padding: 5px 14px;
    }

    .info-row {
        grid-template-columns: 36px minmax(0, 1fr) auto;
        gap: 8px;
        padding: 15px 0;
    }

    .info-icon {
        width: 32px;
        height: 32px;
        font-size: 16px;
    }

    .info-label,
    .info-value {
        font-size: 11px;
    }

    .benefits-card {
        padding: 16px 5px;
        border-radius: 16px;
    }

    .benefit-icon {
        font-size: 23px;
    }

    .benefit-label {
        font-size: 10px;
    }

    .order-card,
    .order-form-card {
        padding: 16px;
    }

    div[data-testid="stChatMessage"] {
        padding: 11px 12px;
    }
}
</style>
""")



# =========================================================
# HEADER
# =========================================================


st.html("""
<div class="kays-header">
    <div class="kays-brand">

        <div class="kays-logo">🎧</div>

        <div>
            <div class="kays-title">Mika</div>

            <div class="kays-subtitle">
                Kays Online Customer Service
            </div>

            <div class="kays-status">
                <span class="status-dot"></span>
                Always On
            </div>
        </div>

    </div>
</div>
""")


# =========================================================
# BANNER PRODUCT IMAGE
# =========================================================

BASE_DIR = Path(__file__).resolve().parent

BANNER_IMAGE = (
    BASE_DIR / "assets" / "kays_ricebowl.png"
)

banner_image_html = ""

if BANNER_IMAGE.exists():

    with open(BANNER_IMAGE, "rb") as image_file:

        image_base64 = base64.b64encode(
            image_file.read()
        ).decode("utf-8")

    banner_image_html = f"""
        <img
            class="banner-product"
            src="data:image/png;base64,{image_base64}"
            alt="Kays Ricebowl"
        >
    """

else:

    banner_image_html = """
        <div class="banner-food">🍱</div>
    """

# =========================================================
# INFORMATION CARD
# =========================================================


# =========================================================
# KAYS INDONESIA INFORMATION
# =========================================================

st.html(f"""
<!-- BRAND BANNER -->
<div class="brand-banner">

<span class="banner-leaf leaf-left"></span>
<span class="banner-leaf leaf-left-two"></span>
<span class="banner-leaf leaf-right"></span>
<span class="banner-leaf leaf-right-two"></span>

    <div class="banner-content">

        <div class="banner-brand">
            Kays Indonesia
        </div>

        <div class="banner-tagline">
            Keep a yummy stories
        </div>

    </div>

    {banner_image_html}

</div>


<!-- OPERATIONAL INFORMATION -->
<div class="info-card">

    <div class="info-row">

        <div class="info-icon">◷</div>

        <div class="info-label">
            Jam Operasional
        </div>

        <div class="info-value">
            09.00 - 21.00
        </div>

    </div>


    <div class="info-row">

        <div class="info-icon">⌖</div>

        <div class="info-label">
            Area Delivery
        </div>

        <div class="info-value">
            Bandar Lampung
        </div>

    </div>


    <div class="info-row">

        <div class="info-icon">▤</div>

        <div class="info-label">
            Pembayaran
        </div>

        <div class="info-value">
            Transfer / QRIS
        </div>

    </div>

</div>


<!-- KAYS BENEFITS -->
<div class="benefits-card">

    <div class="benefit-item">

        <div class="benefit-icon">✧</div>

        <div class="benefit-label">
            Bahan<br>Berkualitas
        </div>

    </div>


    <div class="benefit-item">

        <div class="benefit-icon">♨</div>

        <div class="benefit-label">
            Rasa<br>Authentic
        </div>

    </div>


    <div class="benefit-item">

        <div class="benefit-icon">◇</div>

        <div class="benefit-label">
            Affordable<br>Price
        </div>

    </div>

</div>
""")



# =========================================================
# SESSION STATE
# =========================================================

if "messages" not in st.session_state:

    st.session_state.messages = []


if "complaint_active" not in st.session_state:

    st.session_state.complaint_active = False


if "complaint_step" not in st.session_state:

    st.session_state.complaint_step = None


if "customer_name" not in st.session_state:

    st.session_state.customer_name = ""


if "customer_whatsapp" not in st.session_state:

    st.session_state.customer_whatsapp = ""


if "complaint_text" not in st.session_state:

    st.session_state.complaint_text = ""


# =========================================================
# ORDER SESSION STATE
# =========================================================

if "show_order_form" not in st.session_state:

    st.session_state.show_order_form = False


if "last_order_id" not in st.session_state:

    st.session_state.last_order_id = None


if "last_order_name" not in st.session_state:

    st.session_state.last_order_name = ""


if "last_order_phone" not in st.session_state:

    st.session_state.last_order_phone = ""


if "last_order_items" not in st.session_state:

    st.session_state.last_order_items = 0


if "last_order_total" not in st.session_state:

    st.session_state.last_order_total = 0


# =========================================================
# PHONE NUMBER
# =========================================================

def extract_phone_number(text):

    if not text:

        return None


    patterns = [

        r"(?:\+62|62)[\s\-()]?\d[\d\s\-()]{7,15}",

        r"0\d[\d\s\-()]{8,14}"

    ]


    for pattern in patterns:

        match = re.search(
            pattern,
            text
        )


        if not match:

            continue


        phone = re.sub(
            r"\D",
            "",
            match.group(0)
        )


        if phone.startswith("62"):

            phone = "0" + phone[2:]


        if (
            phone.startswith("08")
            and
            10 <= len(phone) <= 14
        ):

            return phone


    return None


# =========================================================
# ORDER BUTTON
# =========================================================


st.html("""
<div class="order-card">

    <div class="order-title">
        🛒 Mau pesan Kays Indonesia?
    </div>

    <div class="order-subtitle">
        Nikmati hidangan favorit dengan rasa yang istimewa.
        Klik tombol di bawah untuk mulai memesan.
    </div>

</div>
""")



if st.button(
    "🛒 ORDER SEKARANG",
    use_container_width=True
):

    st.session_state.show_order_form = True

    st.session_state.last_order_id = None


# =========================================================
# ORDER FORM
# =========================================================

if st.session_state.show_order_form:

    st.html("""
    <div class="order-form-card">

        <div class="order-title">
            🛒 Buat Pesanan
        </div>

        <div class="order-subtitle">
            Silakan isi data pesanan kakak.
        </div>

    </div>
    """)


    with st.form("order_form"):

        # -------------------------------------------------
        # CUSTOMER
        # -------------------------------------------------

        customer_name = st.text_input(
            "👤 Nama",
            placeholder="Nama kakak"
        )


        customer_whatsapp = st.text_input(
            "📱 WhatsApp",
            placeholder="081234567890"
        )


        st.markdown(
            "#### 🍚 Pilihan Ricebowl"
        )


        # -------------------------------------------------
        # MENU
        # -------------------------------------------------

        sambal_matah_qty = st.number_input(
            "🌶️ Sambal Matah — Rp18.000",
            min_value=0,
            max_value=100,
            value=0,
            step=1
        )


        sambal_bawang_qty = st.number_input(
            "🧅 Sambal Bawang — Rp18.000",
            min_value=0,
            max_value=100,
            value=0,
            step=1
        )


        # -------------------------------------------------
        # TOTAL
        # -------------------------------------------------

        total_items = (
            sambal_matah_qty
            +
            sambal_bawang_qty
        )


        total_price = (
            total_items
            *
            18000
        )


        formatted_total = (
            f"Rp{total_price:,}"
            .replace(",", ".")
        )


        st.markdown(
            f"""
            **Total Pesanan:** {total_items} ricebowl

            **Total Harga:** {formatted_total}
            """
        )


        # -------------------------------------------------
        # NOTES
        # -------------------------------------------------

        notes = st.text_area(
            "📝 Catatan",
            placeholder=(
                "Contoh: sambal dipisah, "
                "atau catatan lainnya."
            )
        )


        # -------------------------------------------------
        # SUBMIT
        # -------------------------------------------------

        submitted = st.form_submit_button(
            "✅ KIRIM PESANAN",
            use_container_width=True
        )


        if submitted:

            # =============================================
            # VALIDASI NAMA
            # =============================================

            if not customer_name.strip():

                st.error(
                    "Nama belum diisi ya kak."
                )

                st.stop()


            # =============================================
            # VALIDASI WHATSAPP
            # =============================================

            phone = extract_phone_number(
                customer_whatsapp
            )


            if not phone:

                st.error(
                    "Nomor WhatsApp belum valid. "
                    "Contoh: 081234567890"
                )

                st.stop()


            # =============================================
            # VALIDASI MENU
            # =============================================

            if total_items <= 0:

                st.error(
                    "Silakan pilih minimal 1 ricebowl."
                )

                st.stop()


            # =============================================
            # SAVE ORDER
            # =============================================

            try:

                order_id = save_order(

                    customer_name=
                        customer_name.strip(),

                    customer_whatsapp=
                        phone,

                    sambal_matah_qty=
                        sambal_matah_qty,

                    sambal_bawang_qty=
                        sambal_bawang_qty,

                    notes=
                        notes.strip()

                )


                # -----------------------------------------
                # SIMPAN HASIL ORDER
                # -----------------------------------------

                st.session_state.last_order_id = (
                    order_id
                )


                st.session_state.last_order_name = (
                    customer_name.strip()
                )


                st.session_state.last_order_phone = (
                    phone
                )


                st.session_state.last_order_items = (
                    total_items
                )


                st.session_state.last_order_total = (
                    total_price
                )


                # -----------------------------------------
                # TUTUP FORM
                # -----------------------------------------

                st.session_state.show_order_form = False


                # -----------------------------------------
                # RERUN
                # -----------------------------------------

                st.rerun()


            except Exception as e:

                print(
                    "ERROR SAVE ORDER:",
                    repr(e)
                )


                st.error(
                    "Maaf kak, pesanan belum berhasil "
                    "disimpan. Silakan coba lagi."
                )


# =========================================================
# ORDER SUCCESS
# =========================================================

if st.session_state.last_order_id is not None:

    order_total = (
        f"Rp{st.session_state.last_order_total:,}"
        .replace(",", ".")
    )


    st.html(
        f"""
        <div class="order-success">

            <div class="order-success-title">
                🎉 Pesanan Berhasil Dibuat!
            </div>

            <div class="order-success-text">

                <strong>
                    Nomor Order #{st.session_state.last_order_id}
                </strong>

                <br><br>

                👤 Nama:
                {st.session_state.last_order_name}

                <br>

                📱 WhatsApp:
                {st.session_state.last_order_phone}

                <br>

                🍚 Total:
                {st.session_state.last_order_items}
                ricebowl

                <br>

                💰 Total Harga:
                {order_total}

                <br><br>

                Pesanan kakak sudah masuk ke sistem
                Kays Kitchen dan akan diproses oleh Admin.

            </div>

        </div>
        """
    )


    if st.button(
        "🛒 Buat Pesanan Baru",
        use_container_width=True
    ):

        st.session_state.last_order_id = None

        st.session_state.last_order_name = ""

        st.session_state.last_order_phone = ""

        st.session_state.last_order_items = 0

        st.session_state.last_order_total = 0

        st.session_state.show_order_form = True

        st.rerun()


# =========================================================
# CHAT TITLE
# =========================================================

st.html("""
<div class="chat-title">
    💬 Chat dengan Mika
</div>
""")


# =========================================================
# DISPLAY CHAT HISTORY
# =========================================================

for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        st.write(
            message["content"]
        )


# =========================================================
# EXTRACT CUSTOMER NAME
# =========================================================

def extract_customer_name(text):

    if not text:

        return None


    text_clean = text.strip()


    # -----------------------------------------------------
    # FORMAT:
    # Nama: Prabowo
    # Nama = Prabowo
    # -----------------------------------------------------

    labeled_patterns = [

        r"\bnama\s*[:=]\s*([A-Za-zÀ-ÿ][A-Za-zÀ-ÿ .'-]{1,40})",

        r"\bnama\s+kakak\s*[:=]?\s*([A-Za-zÀ-ÿ][A-Za-zÀ-ÿ .'-]{1,40})"

    ]


    # -----------------------------------------------------
    # FORMAT:
    # nama saya Prabowo
    # saya Prabowo
    # aku Prabowo
    # -----------------------------------------------------

    normal_patterns = [

        r"\bnama saya\s+([A-Za-zÀ-ÿ][A-Za-zÀ-ÿ .'-]{1,40})",

        r"\bsaya\s+([A-Za-zÀ-ÿ][A-Za-zÀ-ÿ .'-]{1,40})",

        r"\baku\s+([A-Za-zÀ-ÿ][A-Za-zÀ-ÿ .'-]{1,40})"

    ]


    all_patterns = (
        labeled_patterns
        +
        normal_patterns
    )


    forbidden_words = {

        "mau",
        "ingin",
        "pesan",
        "pesanan",
        "order",
        "beli",
        "makan",
        "makanan",
        "minum",
        "komplain",
        "complain",
        "keluhan",
        "kendala",
        "masalah",
        "tumpah",
        "kurang",
        "kekurangan",
        "rusak",
        "bocor",
        "salah",
        "telat",
        "terlambat",
        "tidak",
        "ga",
        "gak",
        "nggak",
        "ada",
        "sambal",
        "nasi",
        "ayam",
        "sedikit",
        "tumpe",
        "tumpeh"

    }


    for pattern in all_patterns:

        match = re.search(
            pattern,
            text_clean,
            re.IGNORECASE
        )


        if not match:

            continue


        candidate = match.group(1).strip()


        # -------------------------------------------------
        # Berhenti di label berikutnya
        # -------------------------------------------------

        candidate = re.split(
            r"\b(?:wa|whatsapp|nomor|no|pesanan|keluhan|komplain)\b",
            candidate,
            maxsplit=1,
            flags=re.IGNORECASE
        )[0].strip()


        candidate = candidate.split(",")[0].strip()


        words = candidate.split()


        if not words:

            continue


        if len(words) > 4:

            continue


        if len(candidate) > 50:

            continue


        # -------------------------------------------------
        # CEGAH KATA KOMPLAIN YANG DIPANJANGKAN
        # -------------------------------------------------

        is_forbidden = False


        for word in words:

            word_clean = word.lower().strip(
                ".,!?;:()[]{}"
            )


            for forbidden in forbidden_words:

                if (
                    word_clean == forbidden
                    or
                    word_clean.startswith(forbidden)
                ):

                    is_forbidden = True

                    break


            if is_forbidden:

                break


        if is_forbidden:

            continue


        if re.search(
            r"\d",
            candidate
        ):

            continue


        return candidate


    return None


# =========================================================
# NAME VALIDATION
# =========================================================

def looks_like_name(text):

    if not text:

        return False


    value = text.strip()


    words = value.split()


    if not words:

        return False


    if len(words) > 4:

        return False


    if len(value) > 50:

        return False


    forbidden_words = {

        "mau",
        "ingin",
        "pesan",
        "pesanan",
        "order",
        "beli",
        "makan",
        "makanan",
        "minum",
        "tumpah",
        "kurang",
        "kekurangan",
        "rusak",
        "bocor",
        "salah",
        "komplain",
        "complain",
        "keluhan",
        "kendala",
        "masalah",
        "telat",
        "terlambat",
        "tidak",
        "ga",
        "gak",
        "nggak",
        "ada",
        "sambal",
        "nasi",
        "ayam",
        "sedikit",
        "isinya",
        "tumpe",
        "tumpeh"

    }


    lowered_words = [

        word.lower()

        for word in words

    ]


    if any(
        word in forbidden_words
        for word in lowered_words
    ):

        return False


    if extract_phone_number(value):

        return False


    if re.search(
        r"\d",
        value
    ):

        return False


    if not re.search(
        r"[A-Za-zÀ-ÿ]",
        value
    ):

        return False


    return True


# =========================================================
# INTENT DETECTION
# =========================================================

def detect_intent(text):

    if not text:

        return "general"


    text_lower = text.lower().strip()


    # -----------------------------------------------------
    # COMPLAINT
    # -----------------------------------------------------

    if is_complaint_message(text_lower):

        return "complaint"


    # -----------------------------------------------------
    # MENU / HARGA
    # -----------------------------------------------------

    menu_keywords = [

        "menu",
        "ricebowl",
        "ayam",
        "sambal",
        "matah",
        "bawang",
        "harga",
        "berapa",
        "harga berapa"

    ]


    if any(
        keyword in text_lower
        for keyword in menu_keywords
    ):

        return "faq"


    # -----------------------------------------------------
    # OPERASIONAL
    # -----------------------------------------------------

    operational_keywords = [

        "buka",
        "tutup",
        "jam buka",
        "jam berapa",
        "lokasi",
        "alamat",
        "dimana",
        "delivery",
        "antar",
        "kirim",
        "bandar lampung",
        "qris",
        "transfer",
        "pembayaran",
        "bayar"

    ]


    if any(
        keyword in text_lower
        for keyword in operational_keywords
    ):

        return "faq"


    # -----------------------------------------------------
    # ORDER INTENT
    # -----------------------------------------------------

    order_keywords = [

        "mau pesan",
        "ingin pesan",
        "mau order",
        "ingin order",
        "pesan ricebowl",
        "order ricebowl",
        "mau beli",
        "ingin beli"

    ]


    if any(
        keyword in text_lower
        for keyword in order_keywords
    ):

        return "order"


    # -----------------------------------------------------
    # DEFAULT
    # -----------------------------------------------------

    return "general"


# =========================================================
# COMPLAINT DETECTION
# =========================================================

def is_complaint_message(text):

    if not text:

        return False


    text = text.lower().strip()


    complaint_keywords = [

        # Komplain umum

        "komplain",
        "complain",
        "keluhan",
        "mengeluh",
        "kecewa",
        "kecewain",

        # Kondisi makanan

        "rusak",
        "tumpah",
        "bocor",
        "kurang",
        "kekurangan",

        # Porsi

        "cuma dikit",
        "cuma sedikit",
        "isinya sedikit",
        "isi sedikit",
        "porsinya sedikit",
        "porsi sedikit",
        "makanannya sedikit",
        "makanan sedikit",

        # Ketidaksesuaian

        "salah",
        "kesalahan",
        "beda",
        "berbeda",
        "tidak sesuai",
        "ga sesuai",
        "gak sesuai",

        # Tidak ada

        "tidak ada",
        "ga ada",
        "gak ada",

        # Pengiriman

        "belum datang",
        "belum sampai",
        "terlambat",
        "telat",

        # Masalah

        "masalah",
        "kendala",
        "buruk",
        "parah",

        # Makanan

        "makanan dingin",
        "nasi dingin",

        # Pesanan

        "pesanan salah",
        "pesanan kurang"

    ]


    return any(
        keyword in text
        for keyword in complaint_keywords
    )


# =========================================================
# EXTRACT LABELED COMPLAINT
# =========================================================

def extract_labeled_complaint(text):

    if not text:

        return None


    patterns = [

        r"\bkeluhan\s*[:=]\s*(.+?)(?=\n|$)",

        r"\bkomplain\s*[:=]\s*(.+?)(?=\n|$)",

        r"\bkendala\s*[:=]\s*(.+?)(?=\n|$)"

    ]


    for pattern in patterns:

        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )


        if match:

            complaint = match.group(1).strip()


            if complaint:

                return complaint


    return None


# =========================================================
# CLEAN COMPLAINT TEXT
# =========================================================

def clean_complaint_text(text):

    if not text:

        return ""


    original = text.strip()


    # -----------------------------------------------------
    # PRIORITAS 1:
    # Kalau ada "Keluhan:" ambil hanya isinya.
    # -----------------------------------------------------

    labeled_complaint = extract_labeled_complaint(
        original
    )


    if labeled_complaint:

        return labeled_complaint.strip(
            " ,.-:"
        )


    complaint = original


    # -----------------------------------------------------
    # Hapus Nama
    # -----------------------------------------------------

    complaint = re.sub(

        r"\bnama\s*[:=]\s*[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ .'-]{1,40}",

        "",

        complaint,

        flags=re.IGNORECASE

    )


    complaint = re.sub(

        r"\bnama saya\s+[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ .'-]{1,40}",

        "",

        complaint,

        flags=re.IGNORECASE

    )


    # -----------------------------------------------------
    # Hapus nomor WA
    # -----------------------------------------------------

    phone = extract_phone_number(
        complaint
    )


    if phone:

        complaint = re.sub(
            re.escape(phone),
            "",
            complaint
        )


    # -----------------------------------------------------
    # Hapus label WA
    # -----------------------------------------------------

    complaint = re.sub(

        r"\b(?:no|nomor|wa|whatsapp)\s*[:=]?\s*",

        "",

        complaint,

        flags=re.IGNORECASE

    )


    # -----------------------------------------------------
    # Hapus informasi pesanan jika ada label
    # -----------------------------------------------------

    complaint = re.sub(

        r"\bpesanan\s*[:=]\s*.+?(?=\n|keluhan|komplain|$)",

        "",

        complaint,

        flags=re.IGNORECASE

    )


    # -----------------------------------------------------
    # Hapus spasi berlebih
    # -----------------------------------------------------

    complaint = re.sub(
        r"\s+",
        " ",
        complaint
    ).strip()


    complaint = complaint.strip(
        " ,.-:"
    )


    # -----------------------------------------------------
    # Kalau hasil masih berupa informasi identitas
    # -----------------------------------------------------

    if complaint.lower() in {

        "saya",
        "aku",
        "nama",
        "wa",
        "whatsapp"

    }:

        return ""


    return complaint


# =========================================================
# SAVE CURRENT COMPLAINT
# =========================================================

def save_current_complaint():

    name = (
        st.session_state.customer_name.strip()
    )


    whatsapp = (
        st.session_state.customer_whatsapp.strip()
    )


    complaint = (
        st.session_state.complaint_text.strip()
    )


    # -----------------------------------------------------
    # VALIDASI SEBELUM DATABASE
    # -----------------------------------------------------

    if not name:

        raise ValueError(
            "Nama customer belum tersedia."
        )


    if not whatsapp:

        raise ValueError(
            "Nomor WhatsApp customer belum tersedia."
        )


    if not complaint:

        raise ValueError(
            "Isi complaint belum tersedia."
        )


    # -----------------------------------------------------
    # SIMPAN
    # -----------------------------------------------------

    complaint_id = save_complaint(

        name,

        whatsapp,

        complaint

    )


    # -----------------------------------------------------
    # DATABASE HARUS MENGEMBALIKAN ID
    # -----------------------------------------------------

    if complaint_id is None:

        raise ValueError(
            "Database tidak mengembalikan nomor laporan."
        )


    return complaint_id


# =========================================================
# RESET COMPLAINT
# =========================================================

def reset_complaint_process():

    st.session_state.complaint_active = False

    st.session_state.complaint_step = None

    st.session_state.complaint_text = ""


# =========================================================
# COMPLETE COMPLAINT PROCESSOR
# =========================================================

def process_complete_complaint(prompt):

    # -----------------------------------------------------
    # Ambil semua informasi dari satu pesan
    # -----------------------------------------------------

    detected_name = extract_customer_name(
        prompt
    )


    detected_phone = extract_phone_number(
        prompt
    )


    detected_complaint = clean_complaint_text(
        prompt
    )


    # -----------------------------------------------------
    # Simpan yang ditemukan
    # -----------------------------------------------------

    if detected_name:

        st.session_state.customer_name = (
            detected_name
        )


    if detected_phone:

        st.session_state.customer_whatsapp = (
            detected_phone
        )


    if (
        detected_complaint
        and
        is_complaint_message(prompt)
    ):

        st.session_state.complaint_text = (
            detected_complaint
        )


    # -----------------------------------------------------
    # Cek kekurangan
    # -----------------------------------------------------

    missing_name = not bool(
        st.session_state.customer_name
    )


    missing_whatsapp = not bool(
        st.session_state.customer_whatsapp
    )


    missing_complaint = not bool(
        st.session_state.complaint_text
    )


    # =====================================================
    # SEMUA LENGKAP
    # =====================================================

    if (
        not missing_name
        and
        not missing_whatsapp
        and
        not missing_complaint
    ):

        try:

            complaint_id = save_current_complaint()


            reset_complaint_process()


            return (
                "Baik kak, terima kasih informasinya. 🙏\n\n"

                "Komplain kakak sudah berhasil saya catat "
                f"dengan nomor laporan **#{complaint_id}**.\n\n"

                "Komplain akan disampaikan kepada Admin "
                "Kays Kitchen untuk ditindaklanjuti.\n\n"

                "Admin akan menghubungi kakak melalui "
                "WhatsApp yang sudah diberikan."
            )


        except Exception as e:

            print(
                "ERROR SAVE COMPLETE COMPLAINT:",
                repr(e)
            )


            return (
                "Maaf kak, komplain belum berhasil "
                "disimpan. 😔\n\n"
                "Silakan coba lagi."
            )


    # =====================================================
    # NAMA KURANG
    # =====================================================

    if missing_name:

        st.session_state.complaint_active = True

        st.session_state.complaint_step = "name"


        return (
            "Mohon maaf ya kak atas kendalanya 🙏\n\n"

            "Saya bantu catat komplainnya agar dapat "
            "ditindaklanjuti oleh Admin Kays Kitchen.\n\n"

            "Boleh saya tahu nama kakak?"
        )


    # =====================================================
    # WHATSAPP KURANG
    # =====================================================

    if missing_whatsapp:

        st.session_state.complaint_active = True

        st.session_state.complaint_step = "whatsapp"


        return (
            f"Terima kasih, kak "
            f"{st.session_state.customer_name}. 😊\n\n"

            "Boleh saya minta nomor WhatsApp kakak "
            "yang bisa dihubungi Admin untuk "
            "menindaklanjuti komplain ini?"
        )


    # =====================================================
    # COMPLAINT KURANG
    # =====================================================

    if missing_complaint:

        st.session_state.complaint_active = True

        st.session_state.complaint_step = "complaint"


        return (
            f"Terima kasih, kak "
            f"{st.session_state.customer_name}. 🙏\n\n"

            "Sekarang boleh ceritakan secara detail "
            "kendala atau komplain yang kakak alami?"
        )


    return None


# =========================================================
# DETECT COMPLETE COMPLAINT
# =========================================================

def has_complete_complaint_data(text):

    if not text:

        return False


    name = extract_customer_name(
        text
    )


    phone = extract_phone_number(
        text
    )


    complaint = clean_complaint_text(
        text
    )


    complaint_detected = is_complaint_message(
        text
    )


    return (
        bool(name)
        and
        bool(phone)
        and
        bool(complaint)
        and
        complaint_detected
    )


# =========================================================
# USER INPUT
# =========================================================

prompt = st.chat_input(
    "Tulis pesan kamu..."
)


if prompt:

    # =====================================================
    # SAVE USER MESSAGE
    # =====================================================

    st.session_state.messages.append({

        "role": "user",

        "content": prompt

    })


    # =====================================================
    # DISPLAY USER MESSAGE
    # =====================================================

    with st.chat_message("user"):

        st.write(prompt)


    answer = None


    # =====================================================
    # ACTIVE COMPLAINT FLOW
    # =====================================================

    if st.session_state.complaint_active:

        # =================================================
        # STEP NAME
        # =================================================

        if st.session_state.complaint_step == "name":

            detected_name = extract_customer_name(
                prompt
            )


            if detected_name:

                st.session_state.customer_name = (
                    detected_name
                )


            elif looks_like_name(prompt):

                st.session_state.customer_name = (
                    prompt.strip()
                )


            else:

                # -----------------------------------------
                # Jangan kehilangan complaint
                # -----------------------------------------

                if is_complaint_message(prompt):

                    complaint = clean_complaint_text(
                        prompt
                    )


                    if complaint:

                        st.session_state.complaint_text = (
                            complaint
                        )


                answer = (
                    "Mohon maaf ya kak atas kendalanya 🙏\n\n"
                    "Saya bantu catat komplainnya.\n\n"
                    "Boleh saya tahu nama kakak?"
                )


            # ------------------------------------------------
            # Kalau nama berhasil
            # ------------------------------------------------

            if (
                not answer
                and
                st.session_state.customer_name
            ):

                phone = extract_phone_number(
                    prompt
                )


                if phone:

                    st.session_state.customer_whatsapp = (
                        phone
                    )


                if is_complaint_message(prompt):

                    complaint = clean_complaint_text(
                        prompt
                    )


                    if complaint:

                        st.session_state.complaint_text = (
                            complaint
                        )


                # --------------------------------------------
                # Semua lengkap
                # --------------------------------------------

                if (
                    st.session_state.customer_whatsapp
                    and
                    st.session_state.complaint_text
                ):

                    try:

                        complaint_id = save_current_complaint()


                        reset_complaint_process()


                        answer = (
                            "Baik kak, terima kasih informasinya. 🙏\n\n"
                            "Komplain kakak sudah berhasil saya catat "
                            f"dengan nomor laporan **#{complaint_id}**.\n\n"
                            "Komplain akan disampaikan kepada Admin "
                            "Kays Kitchen untuk ditindaklanjuti.\n\n"
                            "Admin akan menghubungi kakak melalui "
                            "WhatsApp yang sudah diberikan."
                        )


                    except Exception as e:

                        print(
                            "ERROR SAVE NAME STEP:",
                            repr(e)
                        )


                        answer = (
                            "Maaf kak, komplain belum berhasil "
                            "disimpan. 😔\n\n"
                            "Silakan coba lagi."
                        )


                elif not st.session_state.customer_whatsapp:

                    st.session_state.complaint_step = (
                        "whatsapp"
                    )


                    answer = (
                        f"Terima kasih, kak "
                        f"{st.session_state.customer_name}. 😊\n\n"
                        "Boleh saya minta nomor WhatsApp kakak "
                        "yang bisa dihubungi Admin untuk "
                        "menindaklanjuti komplain ini?"
                    )


                else:

                    st.session_state.complaint_step = (
                        "complaint"
                    )


                    answer = (
                        "Terima kasih, kak. 🙏\n\n"
                        "Sekarang boleh ceritakan secara detail "
                        "kendala atau komplain yang kakak alami?"
                    )


        # =================================================
        # STEP WHATSAPP
        # =================================================

        elif st.session_state.complaint_step == "whatsapp":

            phone = extract_phone_number(
                prompt
            )


            if not phone:

                answer = (
                    "Maaf kak, saya belum bisa mengenali "
                    "nomor WhatsAppnya. 🙏\n\n"

                    "Boleh kirim nomor WhatsApp kakak, "
                    "contohnya 081234567890?"
                )


            else:

                st.session_state.customer_whatsapp = (
                    phone
                )


                if st.session_state.complaint_text:

                    try:

                        complaint_id = save_current_complaint()


                        reset_complaint_process()


                        answer = (
                            "Terima kasih, kak. 🙏\n\n"
                            "Komplain kakak sudah berhasil saya "
                            f"catat dengan nomor laporan **#{complaint_id}**.\n\n"
                            "Komplain akan disampaikan kepada Admin "
                            "Kays Kitchen untuk ditindaklanjuti.\n\n"
                            "Admin akan menghubungi kakak melalui "
                            "WhatsApp yang sudah diberikan."
                        )


                    except Exception as e:

                        print(
                            "ERROR SAVE WHATSAPP STEP:",
                            repr(e)
                        )


                        answer = (
                            "Maaf kak, komplain belum berhasil "
                            "disimpan. 😔\n\n"
                            "Silakan coba lagi."
                        )


                else:

                    st.session_state.complaint_step = (
                        "complaint"
                    )


                    answer = (
                        "Terima kasih, kak. 🙏\n\n"
                        "Sekarang boleh ceritakan secara detail "
                        "kendala atau komplain yang kakak alami?"
                    )


        # =================================================
        # STEP COMPLAINT
        # =================================================

        elif st.session_state.complaint_step == "complaint":

            complaint = clean_complaint_text(
                prompt
            )


            if not complaint:

                answer = (
                    "Boleh ceritakan sedikit lebih detail "
                    "tentang kendalanya ya kak? 🙏"
                )


            else:

                st.session_state.complaint_text = (
                    complaint
                )


                try:

                    complaint_id = save_current_complaint()


                    reset_complaint_process()


                    answer = (
                        "Baik kak, terima kasih informasinya. 🙏\n\n"

                        "Komplain kakak sudah berhasil saya catat "
                        f"dengan nomor laporan **#{complaint_id}**.\n\n"

                        "Komplain akan disampaikan kepada Admin "
                        "Kays Kitchen untuk ditindaklanjuti.\n\n"

                        "Admin akan menghubungi kakak melalui "
                        "WhatsApp yang sudah diberikan."
                    )


                except Exception as e:

                    print(
                        "ERROR SAVE COMPLAINT STEP:",
                        repr(e)
                    )


                    answer = (
                        "Maaf kak, komplain belum berhasil "
                        "disimpan. 😔\n\n"
                        "Silakan coba lagi."
                    )


    # =====================================================
    # START NEW COMPLAINT
    # =====================================================

    elif (

        has_complete_complaint_data(prompt)

        or

        is_complaint_message(prompt)

    ):

        answer = process_complete_complaint(
            prompt
        )


    # =====================================================
    # INTENT DETECTION
    # =====================================================

    if answer is None:

        intent = detect_intent(
            prompt
        )


        print(
            "===================================="
        )


        print(
            "INTENT DETECTED:",
            intent
        )


        print(
            "MESSAGE:",
            prompt
        )


        print(
            "===================================="
        )


    # =====================================================
    # NORMAL CUSTOMER SERVICE
    # =====================================================

    if answer is None:

        try:

            chat_history = []


            for message in st.session_state.messages:

                chat_history.append({

                    "role":
                        message["role"],

                    "content":
                        message["content"]

                })


            response = client.responses.create(

                model="gpt-5-mini",

                instructions=INSTRUCTIONS,

                input=chat_history

            )


            answer = response.output_text


        except Exception as e:

            print(
                "ERROR OPENAI:",
                repr(e)
            )


            answer = (
                "Maaf kak, Mika sedang mengalami "
                "gangguan koneksi. 😔\n\n"
                "Silakan coba beberapa saat lagi."
            )


    # =====================================================
    # DISPLAY ASSISTANT RESPONSE
    # =====================================================

    with st.chat_message(
        "assistant"
    ):

        st.write(
            answer
        )


    # =====================================================
    # SAVE ASSISTANT RESPONSE
    # =====================================================

    st.session_state.messages.append({

        "role": "assistant",

        "content": answer

    })


# =========================================================
# FOOTER
# =========================================================

st.html("""
<div class="kays-footer">

    <div class="footer-main">
        Online Customer Service
    </div>

    <div class="footer-copy">
        © 2026 Kays Kitchen
    </div>

</div>
""")