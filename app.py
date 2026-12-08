
import streamlit as st
from pathlib import Path
import base64
from datetime import datetime, time
from zoneinfo import ZoneInfo
import sqlite3
import json

# --------------------------------------------------
# WEBSITE SETTINGS
# --------------------------------------------------

st.set_page_config(
    page_title="Enchanted Coffee House",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)
# --------------------------------------------------
# DATABASE SETUP
# --------------------------------------------------

DB_PATH = Path(__file__).resolve().parent / "enchanted_coffee.db"


def init_database():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS accounts (
                email TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                points INTEGER NOT NULL DEFAULT 0
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_email TEXT,
                customer_name TEXT NOT NULL,
                order_date TEXT NOT NULL,
                items TEXT NOT NULL,
                total REAL NOT NULL,
                points_earned INTEGER NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'Preparing',
                FOREIGN KEY (customer_email) REFERENCES accounts(email)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS reservations (
                reservation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                customer_email TEXT NOT NULL,
                phone_number TEXT NOT NULL,
                reservation_date TEXT NOT NULL,
                reservation_time TEXT NOT NULL,
                guests INTEGER NOT NULL,
                special_requests TEXT,
                status TEXT NOT NULL DEFAULT 'Pending'
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                customer_email TEXT NOT NULL,
                rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
                comments TEXT,
                submission_date TEXT NOT NULL
            )
        """)
        conn.commit()


init_database()
def get_account(email):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        account = conn.execute(
            "SELECT * FROM accounts WHERE email = ?",
            (email,)
        ).fetchone()

        return dict(account) if account else None
def get_order_history(email):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        orders = conn.execute(
            """
            SELECT * FROM orders
            WHERE customer_email = ?
            ORDER BY order_id DESC
            """,
            (email,)
        ).fetchall()

        return [dict(order) for order in orders]

# --------------------------------------------------
# WEBSITE NAVIGATION
# --------------------------------------------------

st.sidebar.title("Enchanted Coffee House")


# Sidebar navigation with icons
pages = {
    "⌂  Home": "Home",
    "ⓘ  About Us": "About Us",
    "◷  Business Hours": "Business Hours",
    "☕  Menu": "Menu",
    "♙  My Account": "My Account",
    "▣  Order Online": "Order Online",
    "✧ Find Your Perfect Sip": "Find Your Perfect Sip",
    "▦  Reserve a Table": "Reserve a Table",
    "✉  Contact & Feedback": "Contact & Feedback",

}

if "current_page" not in st.session_state:
    st.session_state.current_page = "Home"
for label, page_name in pages.items():
    is_selected = st.session_state.current_page == page_name

    if st.sidebar.button(
        label,
        key=f"nav_{page_name}",
        type="primary" if is_selected else "secondary"
    ):
        st.session_state.current_page = page_name
        st.rerun()

page = st.session_state.current_page



# --------------------------------------------------
# LOAD BACKGROUND IMAGE
# --------------------------------------------------

def get_image_base64(image_path):
    image_bytes = Path(image_path).read_bytes()
    return base64.b64encode(image_bytes).decode()

cafe_image = get_image_base64("images/cafe_interior.png")

# --------------------------------------------------
# WEBSITE STYLING
# --------------------------------------------------

st.markdown("""
<style>

/* Hide Streamlit toolbar */


/* Hide Deploy controls */
[data-testid="stToolbar"] {
    display: none !important;
}


[data-testid="stMainMenu"] {
    display: none;
}

/* Main website colors */
.stApp {
    background-color: #FAF7F2;
    color: #55433D;
}


/* Sidebar navigation buttons */
[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    background-color: transparent !important;
    color: #F8F1E9 !important;
    border: none !important;
    border-radius: 8px;
    text-align: left;
    justify-content: flex-start;
    padding: 10px 14px;
    font-size: 14px;
    box-shadow: none;
}

/* Sidebar button text */
[data-testid="stSidebar"] .stButton > button p {
    color: #F8F1E9 !important;
}

/* Highlight when hovering */
[data-testid="stSidebar"] .stButton > button:hover {
    background-color: #65496C !important;
    color: #F8F1E9 !important;
}
/* Highlight the currently selected sidebar page */
[data-testid="stSidebar"] button[kind="primary"] {
    background-color: #65496C !important;
    color: #F8F1E9 !important;
    border-radius: 8px;
    font-weight: 600;
}

/* Keep selected page highlighted on hover */
[data-testid="stSidebar"] button[kind="primary"]:hover {
    background-color: #65496C !important;
}
/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #49304F;
}

[data-testid="stSidebar"] * {
    color: #F8F1E9;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #F8F1E9 !important;
}

[data-testid="stSidebar"] [data-testid="stWidgetLabel"],
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    color: #F8F1E9;
}

/* About Us page fonts */
@import url('https://fonts.googleapis.com/css2?family=Allura&family=Cormorant+Garamond:ital,wght@0,400;1,400&family=Lato:wght@400;600&display=swap');

/* About Us logo and heading side by side */
.about-header {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 100%;
    min-height: 170px;
}

.about-header .about-logo {
    position: absolute;
    left: 0;
    top: 50%;
    transform: translateY(-50%);
    margin-bottom: 0;
}

.about-header .about-logo img {
    width: 240px;
    max-width: 100%;
}

.about-header .about-heading {
    text-align: center;
}


.about-header .about-heading h1 {
    white-space: nowrap;
    display: inline-block;
    background-color: #65496C;
    color: #F8F1E9 !important;
    padding: 12px 35px;
    border-radius: 16px;
}


@media (max-width: 700px) {
    .about-header {
        flex-direction: column;
        gap: 10px;
    }

    .about-header .about-heading {
        text-align: center;
    }

    .about-header .about-heading h1 {
        white-space: normal;
    }
}

/* About Us logo */
.about-logo {
    display: flex;
    justify-content: center;
    margin-bottom: 5px;
}

.about-logo img {
    width: 230px;
    max-width: 75%;
    height: auto;
    object-fit: contain;
}

/* About Us description spacing */
.about-description {
    max-width: 850px;
    margin: 20px auto 0;
    text-align: center;
}

/* Elegant About Us description font */
.about-description p {
    font-family: 'Allura', cursive !important;
    font-size: 21px;
    font-weight: 400;
    line-height: 1.5;
    color: #382642 !important;
}


/* Dark espresso quote banner */
.about-quote {
    max-width: 750px;
    margin: 20px auto 0;
    padding: 12px 20px;
    background-color: #2C1B16;
    border-radius: 12px;
    text-align: center;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 15px;

}

.about-quote p {
    font-family: 'Allura', cursive !important;
    font-size: 32px;
    font-weight: 400;
    line-height: 1.3;
    color: #F8F1E9 !important;
    margin: 0;
}

.quote-decoration {
    color: #F8F1E9;
    font-size: 20px;
    white-space: nowrap;
    font-family: Georgia, serif;
}


/* About Us Feature Cards */
.about-features {
    max-width: 750px;
    margin: 20px auto 0;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 15px;
}

.about-feature-card {
    background-color: #65496C;
    border: 1px solid #806487;
    border-radius: 12px;
    padding: 18px 12px;
    text-align: center;
}

.about-feature-card .feature-icon {
    color: #F8F1E9;
    font-size: 25px;
    margin-bottom: 8px;
}

.about-feature-card h3 {
    color: #F8F1E9 !important;
    font-family: 'Lato', sans-serif;
    font-size: 19px;
    margin: 5px 0;
}

.about-feature-card p {
    color: #F8F1E9 !important;
    font-family: 'Lato', sans-serif;
    font-size: 13px;
    margin: 5px 0 0;
}


/* About Us page layout */
.about-page {
    background-color: #FAF7F2;
    padding: 10px 35px;
    text-align: center;
    color: #382642;
    font-family: 'Lato', sans-serif;
}

/* Elegant cursive heading */
.about-heading h1 {
    font-family: 'Allura', cursive !important;
    font-size: clamp(42px, 5vw, 64px);
    font-weight: 400;
    color: #382642 !important;
    margin-bottom: 0;
    line-height: 1.2;
}

/* Espresso-colored tagline */
.about-heading p {
    font-family: 'Cormorant Garamond', serif;
    font-size: 30px;
    font-style: italic;
    color: #3B241C !important;
    margin-top: 0;
}

/* General headings */
h1, h2, h3 {
    color: #382642;
    font-family: Georgia, serif;
}

/* Standard buttons */
.stButton > button {
    background-color: #49304F;
    color: #FAF7F2 !important;
    border-radius: 8px;
    border: none;
    padding: 10px 24px;
}

.stButton > button p {
    color: #FAF7F2 !important;
}

.stButton > button:hover {
    background-color: #382642;
    color: #FAF7F2 !important;
}

/* Remove default page margins */
[data-testid="stMain"] .block-container {
    max-width: 100%;
    padding: 0;
}
/* Remove the white space above the homepage image */
[data-testid="stMain"] {
    padding-top: 0 !important;
}

[data-testid="stMain"] .block-container {
    padding-top: 0 !important;
    margin-top: 0 !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}
/* Hide Streamlit's top decoration */
[data-testid="stDecoration"] {
    display: none;
}

[data-testid="stSidebarCollapsedControl"] {
    position: fixed !important;
    top: 12px !important;
    left: 12px !important;
    z-index: 1001 !important;
}

/* Full-screen homepage background */
.cafe-hero {
    position: fixed;
    top: 0;
    bottom: 0;
    left: 0;
    right: 0;
    z-index: 0;

    background-image:
        linear-gradient(
            to bottom,
            rgba(20, 10, 20, 0) 45%,
            rgba(30, 15, 25, 0.25) 70%,
            rgba(30, 15, 25, 0.82) 100%
        ),
        url("CAFE_IMAGE_PLACEHOLDER");

    background-size: cover;
    background-position: center;
}

/* Homepage tagline */

.hero-tagline {
    position: fixed;
    bottom: 110px;
    left: calc(50% + 150px);
    transform: translateX(-50%);
    z-index: 2;

    width: calc(100% - 340px);
    text-align: center;
    color: #FAF7F2 !important;
    font-family: Georgia, serif;
    font-style: italic;
    font-size: clamp(24px, 3vw, 42px);
    text-shadow: 0 2px 8px rgba(0,0,0,0.35);
}


/* Homepage button positioning */
.hero-button {
    position: fixed;
    bottom: 35px;
    left: 50%;
    transform: translateX(-50%);
    z-index: 3;
}

/* Make homepage button larger */
.hero-button button {
    min-width: 220px;
    background-color: #49304F;
    border: 1px solid #FAF7F2;
    color: #FAF7F2;
    font-size: 17px;
}

/* Rounded edges for menu category bar */
.st-key-menu_category button:first-child {
    border-radius: 20px 0 0 20px !important;
}

.st-key-menu_category button:last-child {
    border-radius: 0 20px 20px 0 !important;
}
/* Menu category buttons */
.st-key-menu_category button[data-testid="stBaseButton-segmented_control"] {
    background-color: #4B342B !important;
    color: #FAF7F2 !important;
    border-color: #4B342B !important;
}

/* Selected menu category */
.st-key-menu_category button[kind="segmented_controlActive"] {
    background-color: #EADFD3 !important;
    color: #4B342B !important;
    border: none !important;
    box-shadow: inset 0 0 0 1px #EADFD3;
    border-radius: 20px 0 0 20px !important;
    font-weight: 600 !important;
}
/* Rounded edges for menu category bar */
.st-key-order_category button:first-child {
    border-radius: 20px 0 0 20px !important;
}

.st-key-order_category button:last-child {
    border-radius: 0 20px 20px 0 !important;
}
/* Menu category buttons */
.st-key-order_category button[data-testid="stBaseButton-segmented_control"] {
    background-color: #4B342B !important;
    color: #FAF7F2 !important;
    border-color: #4B342B !important;
}

/* Selected menu category */
.st-key-order_category button[kind="segmented_controlActive"] {
    background-color: #EADFD3 !important;
    color: #4B342B !important;
    border: none !important;
    box-shadow: inset 0 0 0 1px #EADFD3;
    border-radius: 20px 0 0 20px !important;
    font-weight: 600 !important;
}
/* Order Online customization buttons */
.st-key-drink_temperature button,
.st-key-milk_choice button,
.st-key-tea_temperature button {
    background-color: #EADFD3 !important;
    color: #4B342B !important;
    border: none !important;
    border-radius: 20px !important;
}

/* Selected customization buttons */
.st-key-drink_temperature button[kind="segmented_controlActive"],
.st-key-milk_choice button[kind="segmented_controlActive"],
.st-key-tea_temperature button[kind="segmented_controlActive"] {
    background-color: #65496C !important;
    color: white !important;
}
/* Order Online form card */
.st-key-order_form_card {
    background-color: #F5EDE7 !important;
    border: 1px solid #DCC9D0 !important;
    border-radius: 14px !important;
    padding: 12px !important;
}
/* Your Cart card styling */
.st-key-cart_card {
    background-color: #F6ECE7 !important;
    border: 1px solid #E2C9D5 !important;
    border-radius: 12px !important;
}
/* My Account cards */
.st-key-login_card,
.st-key-register_card {
    background-color: #F5EDE7 !important;
    border: 1px solid #DCC9D0 !important;
    border-radius: 14px !important;
    padding: 16px !important;
}

/* My Account card headings */
.st-key-login_card h3,
.st-key-register_card h3 {
    color: #65496C !important;
}
/* Customer dashboard cards */
.st-key-profile_card,
.st-key-rewards_card,
.st-key-history_card {
    background-color: #F5EDE7 !important;
    border: 1px solid #DCC9D0 !important;
    border-radius: 14px !important;
    padding: 16px !important;
}

/* Customer dashboard headings */
.st-key-profile_card h3,
.st-key-rewards_card h3,
.st-key-rewards_card h2,
.st-key-history_card h3 {
    color: #65496C !important;
}

/* Enchanted Rewards progress bar */
.st-key-rewards_card [data-baseweb="progress-bar"] > div > div {
    background-color: #EADFD3 !important;
}

.st-key-rewards_card [data-baseweb="progress-bar"] > div > div > div {
    background-color: #65496C !important;
}
/* Reservation page cards */
.st-key-reservation_card,
.st-key-reservation_info_card {
    background-color: #F5EDE7 !important;
    border: 1px solid #DCC9D0 !important;
    border-radius: 14px !important;
    padding: 16px !important;
}

/* Reservation card headings */
.st-key-reservation_card h3,
.st-key-reservation_info_card h3 {
    color: #65496C !important;
}
/* Contact & Feedback cards */
.st-key-contact_card,
.st-key-feedback_card {
    background-color: #F5EDE7 !important;
    border: 1px solid #DCC9D0 !important;
    border-radius: 14px !important;
    padding: 12px !important;
}

.st-key-contact_card h3,
.st-key-feedback_card h3 {
    color: #65496C !important;
}
</style>
""".replace("CAFE_IMAGE_PLACEHOLDER",
            f"data:image/png;base64,{cafe_image}"),
            unsafe_allow_html=True)

# --------------------------------------------------
# HOMEPAGE
# --------------------------------------------------

if page == "Home":

    st.markdown(
        '<div class="cafe-hero"></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="hero-tagline">'
        'Where every cup feels like a little magic.'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="hero-button"></div>',
        unsafe_allow_html=True
    )

    # Position the real Streamlit button at the bottom
    st.markdown("""
    <style>
    
[data-testid="stMain"] div[data-testid="stButton"] {
    position: fixed;
    bottom: 35px;
    left: calc(50% + 150px);
    transform: translateX(-50%);
    z-index: 5;
    width: 240px;
}

[data-testid="stMain"] div[data-testid="stButton"] button {
    width: 100%;
    min-width: 0;
    border: 1px solid #FAF7F2;
    border-radius: 8px;
    background-color: #49304F;
    color: #FAF7F2 !important;
    padding: 12px 20px;
}

    </style>
    """, unsafe_allow_html=True)

    if st.button("Explore Our Menu"):
        st.session_state.current_page = "Menu"
        st.rerun()

# --------------------------------------------------
# OTHER WEBSITE PAGES
# --------------------------------------------------

elif page == "About Us":

    logo_base64 = get_image_base64("images/enchanted_logo.png")

    st.markdown(
        f"""

<div class="about-page">
<div class="about-header">
<div class="about-logo">
<img src="data:image/png;base64,{logo_base64}">
</div>
<div class="about-heading">
<h1>A Little About Us</h1>
</div>
</div>

<div class="about-description">
<p>At Enchanted Coffee House, we believe coffee is more than just a drink. It's an experience that brings people together and makes everyday moments special. From rich espresso and handcrafted lattes to refreshing iced beverages and delicious pastries, our menu offers something for everyone. Whether you're catching up with friends, studying, working, or simply enjoying a peaceful moment, our cozy and welcoming atmosphere is designed to make you feel at home. With customizable drinks, convenient online ordering, and our AI Coffee Assistant offering personalized recommendations, we combine the charm of a traditional coffee house with modern innovation to make every visit a little more magical.</p>
</div>


<div class="about-quote">
<span class="quote-decoration">✧ ─</span>
<p>Come for the coffee. Stay for the magic.</p>
<span class="quote-decoration">─ ✧</span>
</div>


<div class="about-features">
<div class="about-feature-card">
<div class="feature-icon">&#9749;&#65038;</div>
<h3>Crafted with Care</h3>
<p>Every cup made special.</p>
</div>

<div class="about-feature-card">
<div class="feature-icon">♡</div>
<h3>Warm &amp; Welcoming</h3>
<p>A place for everyone.</p>
</div>

<div class="about-feature-card">
<div class="feature-icon">✧</div>
<h3>Magical Moments</h3>
<p>The little things matter.</p>
</div>
</div>

</div>
            """,
        unsafe_allow_html=True
    )

elif page == "Business Hours":

    business_hours = {
        "Monday": ("07:00", "19:00"),
        "Tuesday": ("07:00", "19:00"),
        "Wednesday": ("07:00", "19:00"),
        "Thursday": ("07:00", "19:00"),
        "Friday": ("07:00", "22:00"),
        "Saturday": ("10:00", "22:00"),
        "Sunday": ("10:00", "22:00")
    }

    now = datetime.now(ZoneInfo("America/Detroit"))
    today = now.strftime("%A")

    opening, closing = business_hours[today]

    opening_time = time.fromisoformat(opening)
    closing_time = time.fromisoformat(closing)

    is_open = opening_time <= now.time() < closing_time

    formatted_open = opening_time.strftime("%I:%M %p").lstrip("0")
    formatted_close = closing_time.strftime("%I:%M %p").lstrip("0")

    status = "Open" if is_open else "Closed"


    st.markdown("""
    <div style="text-align: center; margin: 15px auto 30px;">
        <h1 style="
            display: inline-block;
            background-color: #65496C;
            color: #F8F1E9;
            font-family: 'Allura', cursive;
            font-size: 64px;
            font-weight: 400;
            padding: 12px 40px;
            border-radius: 16px;
            margin: 0;
        ">Business Hours</h1>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div style="
        max-width: 750px;
        margin: 0 auto 25px;
        padding: 25px;
        background-color: #E9DFEC;
        border-radius: 16px;
        text-align: center;
        color: #382642;
    ">
        <div style="font-size: 28px; color: #49304F;">◷</div>
        <h2 style="color: #382642; margin: 5px 0 15px;">
            Today's Hours
        </h2>
        <p style="color: #382642; margin: 5px 0;">
            {now.strftime('%A, %B %d, %Y')}
        </p>
        <h3 style="color: #49304F; margin: 10px 0;">
            {formatted_open} – {formatted_close}
        </h3>
        <p style="color: #382642; margin: 5px 0;">
            Current time: {now.strftime('%I:%M %p').lstrip('0')}
        </p>
        <p style="
            color: {'#366B49' if is_open else '#A33A3A'};
            font-weight: bold;
            font-size: 18px;
            margin: 12px 0 0;
        ">
            ● {status}
        </p>
    </div>
        """, unsafe_allow_html=True)

    schedule_rows = ""

    for i, (day, (opening, closing)) in enumerate(business_hours.items()):
        open_display = time.fromisoformat(opening).strftime("%I:%M %p").lstrip("0")
        close_display = time.fromisoformat(closing).strftime("%I:%M %p").lstrip("0")


        row_color = "#E8D9CC" if i % 2 == 0 else "#F2E8DF"


        schedule_rows += f"""
    <div style="display: flex; justify-content: space-between;
                padding: 10px 18px; background-color: {row_color};
                border-radius: 8px; margin-bottom: 5px; color: #38251E;">
        <span style="font-weight: 600;">{day}</span>
        <span>{open_display} – {close_display}</span>
    </div>
    """

    st.markdown(f"""
    <div style="max-width: 750px; margin: 0 auto 25px;">
        <div style="background-color: #2C1B16; color: #F8F1E9;
                    text-align: center; padding: 14px;
                    border-radius: 12px; font-size: 24px;
                    font-weight: 600; margin-bottom: 12px;">
            Our Weekly Hours
        </div>
        {schedule_rows}
    </div>
        """, unsafe_allow_html=True)


elif page == "Menu":
    st.markdown("""
    <div style="text-align: center; margin: 15px auto 30px;">
        <h1 style="
            display: inline-block;
            background-color: #65496C;
            color: #F8F1E9;
            font-family: 'Allura', cursive;
            font-size: 64px;
            font-weight: 400;
            padding: 12px 40px;
            border-radius: 16px;
            margin: 0;
        ">Our Menu</h1>
    </div>
        """, unsafe_allow_html=True)
    menu_categories = [
        "Coffee",
        "Enchanted Signatures",
        "Matcha Bar",
        "Teas & Refreshers",
        "Pastries & Desserts"
    ]
    left_space, menu_center, right_space = st.columns([1, 6, 1])

    with menu_center:
        selected_category = st.segmented_control(
            label="",
            options=menu_categories,
            default="Coffee",
            key="menu_category",
            width="stretch"
        )

    if selected_category == "Coffee":
        st.markdown(
            "<p style='text-align:center; color:#65496C; font-style:italic;'>"
            "$6 ea. (All drinks available hot or iced.)"
            "</p>",
            unsafe_allow_html=True
        )
        spacer, col1, col2, col3 = st.columns(
            [0.15, 1, 1, 1],
            gap="medium"
        )
        with col1:
            st.image(
                "menu_images/Vanilla Latte with Orchid and Beans-4.png",
                width=250
            )
            st.markdown("**Vanilla Latte**")
            st.write("Smooth espresso, creamy milk, and sweet vanilla.")
        with col2:
            st.image(
                "menu_images/midnight_mocha.png",
                width=250
            )
            st.markdown("**Café Mocha**")
            st.write("Rich espresso blended with chocolate and creamy milk.")
        with col3:
            st.image(
                "menu_images/Caramel Macchiato Still Life-2.png",
                width=250
            )
            st.markdown("**Caramel Macchiato**")
            st.write("Espresso layered with vanilla milk and caramel drizzle.")
        spacer2, col4, col5, col6 = st.columns(
              [0.15, 1, 1, 1],
              gap="medium"
          )
        with col4:
            st.image(
                "menu_images/Brown Sugar Espresso with Lavender Accents-6.png",
                width=250
            )
            st.markdown("**Brown Sugar Shaken Espresso**")
            st.write("Espresso shaken with brown sugar and ice.")
        with col5:
            st.image(
                "menu_images/honey_cloud_latte.png",
                width=250
            )
            st.markdown("**Honey Cloud Latte**")
            st.write("Espresso with honey-infused milk and soft, creamy foam.")
        with col6:
            st.image(
                "menu_images/Iced White Mocha with Whipped Cream-5.png",
                width=250
            )
            st.markdown("**White Chocolate Mocha**")
            st.write("Espresso blended with white chocolate and creamy milk.")

    elif selected_category == "Enchanted Signatures":
        st.markdown(
            "<p style='text-align:center; color:#65496C; font-style:italic;'>"
            "$8 ea. (All drinks available hot or iced.)"
            "</p>",
            unsafe_allow_html=True
        )
        spacer, sig1, sig2, sig3 = st.columns(
            [0.15, 1, 1, 1],
            gap="medium"
        )
        with sig1:
            st.image(
                "menu_images/Lavender Latte on Mauve Surface.png",
                width=250
            )
            st.markdown("**Enchanted Lavender Latte**")
            st.write("Smooth espresso blended with creamy milk and delicate lavender.")
        with sig2:
            st.image(
                "menu_images/Rose Swirl Iced Latte.png",
                width=250
            )
            st.markdown("**Rose Vanilla Dream**")
            st.write("A dreamy blend of fragrant rose, sweet vanilla, creamy milk, and espresso.")
        with sig3:
            st.image(
                "menu_images/toasted_marshmallow_latte.png",
                width=250
            )
            st.markdown("**Toasted Marshmallow Latte**")
            st.write("Rich espresso with toasted marshmallow sweetness, creamy milk, and a fluffy marshmallow topping.")

    elif selected_category == "Matcha Bar":
        st.markdown(
            "<p style='text-align:center; color:#65496C; font-style:italic;'>"
            "$6 ea. (All drinks available hot or iced.)"
            "</p>",
            unsafe_allow_html=True
        )
        spacer, matcha1, matcha2, matcha3 = st.columns(
            [0.15, 1, 1, 1],
            gap="medium"
        )
        with matcha1:
            st.image(
                "menu_images/Lavender Matcha on Marble-4.png",
                width=250
            )
            st.markdown("**Lavender Matcha Latte**")
            st.write("Earthy matcha blended with delicate lavender and creamy milk.")
        with matcha2:
            st.image(
                "menu_images/Strawberry Matcha Latte Still Life-3.png",
                width=250
            )
            st.markdown("**Strawberry Matcha Latte**")
            st.write("Smooth matcha layered with sweet strawberry purée and creamy milk.")
        with matcha3:
            st.image(
                "menu_images/Vanilla Matcha Latte Still Life-5.png",
                width=250
            )
            st.markdown("**Vanilla Cloud Matcha**")
            st.write("Smooth matcha with sweet vanilla milk and fluffy vanilla cold foam.")
    elif selected_category == "Teas & Refreshers":
        st.markdown(
            "<p style='text-align:center; color:#65496C; font-style:italic;'>"
            "$5 ea. (All teas available hot or iced. Refreshers are served iced.)"
            "</p>",
            unsafe_allow_html=True
        )
        spacer, tea1, tea2, tea3 = st.columns(
            [0.15, 1, 1, 1],
            gap="medium"
        )
        with tea1:
            st.image(
                "menu_images/Berry Hibiscus Iced Tea Still Life-4.png",
                width=250
            )
            st.markdown("**Berry Hibiscus Tea**")
            st.write("A vibrant herbal tea infused with hibiscus and sweet mixed berries.")
        with tea2:
            st.image(
                "menu_images/Iced Peach Tea with Mint and Blossoms-3.png",
                width=250
            )
            st.markdown("**Peach Iced Tea**")
            st.write("Refreshing black tea infused with juicy peach flavor.")
        with tea3:
            st.image(
                "menu_images/Steaming Mint Lemon Tea Still Life-5.png",
                width=250
            )
            st.markdown("**Lemon Mint Tea**")
            st.write("A refreshing blend of zesty lemon and aromatic mint.")
        spacer2, ref1, ref2, ref3 = st.columns(
            [0.15, 1, 1, 1],
            gap="medium"
        )
        with ref1:
            st.image(
                "menu_images/Strawberry Ice Drink with Flowers-1.png",
                width=250
            )
            st.markdown("**Strawberry Açaí Refresher**")
            st.write("A fruity blend of sweet strawberry and açaí flavors served over ice.")
        with ref2:
            st.image(
                "menu_images/Mango Passionfruit Drink with Fresh Garnishes-2.png",
                width=250
            )
            st.markdown("**Mango Passionfruit Refresher**")
            st.write("Tropical mango and tangy passionfruit blended into a refreshing iced drink.")
        with ref3:
            st.image(
                "menu_images/Sparkling Blueberry Lemonade with Mint.png",
                width=250
            )
            st.markdown("**Sparkling Blueberry Lemonade**")
            st.write("Sweet blueberries, tangy lemonade, and sparkling water.")
    elif selected_category == "Pastries & Desserts":
        st.markdown(
            "<p style='text-align:center; color:#65496C; font-style:italic;'>"
            "$3 ea."
            "</p>",
            unsafe_allow_html=True
        )
        # First row
        spacer, pastry1, pastry2, pastry3 = st.columns(
            [0.15, 1, 1, 1],
            gap="medium"
        )

        with pastry1:
            st.image(
                "menu_images/Chocolate Croissant Cafe Delight-2.png",
                width=250
             )
            st.markdown("**Chocolate Croissant**")
            st.write("A golden, flaky croissant filled with rich, melted chocolate.")

        with pastry2:
            st.image(
                "menu_images/Golden Blueberry Muffin Close-Up-3.png",
                width=250
            )
            st.markdown("**Blueberry Muffin**")
            st.write("A soft, buttery muffin bursting with juicy blueberries.")

        with pastry3:
            st.image(
                "menu_images/Glazed Cinnamon Roll on Mauve Plate-6.png",
                width=250
            )
            st.markdown("**Cinnamon Roll**")
            st.write("A soft cinnamon-swirled pastry topped with sweet cream cheese icing.")

        # Keep your existing second-row st.columns(...) code here.
        spacer2, pastry4, pastry5, pastry6 = st.columns(
             [0.15, 1, 1, 1],
            gap="medium"
        )
        with pastry4:
            st.image(
                "menu_images/Salted Chocolate Chip Cookie on Ceramic Plate-4.png",
                width=250
            )
            st.markdown("**Chocolate Chip Cookie**")
            st.write("A soft-baked cookie with rich chocolate chips and golden edges.")

        with pastry5:
            st.image(
                "menu_images/Cocoa-Dusted Tiramisu Slice-5.png",
                width=250
            )
            st.markdown("**Tiramisu**")
            st.write("Layers of espresso-soaked sponge and creamy mascarpone, finished with cocoa powder.")

        with pastry6:
            st.image(
                "menu_images/Raspberry Danish with Cream Filling-1.png",
                width=250
            )
            st.markdown("**Raspberry Danish**")
            st.write("A buttery, flaky Danish pastry filled with sweet-tart raspberries.")

elif page == "Order Online":
    if "cart" not in st.session_state:
        st.session_state.cart = []
    st.markdown(
        """
        <div style="text-align:center; margin-bottom:30px;">
            <span style="
                display:inline-block;
                background-color:#65496C;
                color:#FAF7F2;
                font-family:'Allura', cursive;
                font-size:52px;
                padding:5px 35px;
                border-radius:12px;
            ">
                Order Online
            </span>
            <p style="
                color:#4B342B;
                font-size:16px;
                margin-top:15px;
            ">
                Your favorite coffee, made just for you.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    order_categories = [
        "Coffee",
        "Enchanted Signatures",
        "Matcha Bar",
        "Teas & Refreshers",
        "Pastries & Desserts"
    ]

    left_space, category_center, right_space = st.columns([1, 4, 1])

    with category_center:
        order_category = st.segmented_control(
            label="Choose a category",
            options=order_categories,
            default="Coffee",
            key="order_category",
            label_visibility="collapsed",
            width="stretch"
        )
    st.markdown("<br>", unsafe_allow_html=True)

    left_margin, order_left, order_right, right_margin = st.columns(
        [0.2, 1.2, 1, 0.2],
        gap="medium"
    )

    with order_left:
        with st.container(border=True, key="order_form_card"):
            st.markdown("### Place Your Order")
            if order_category == "Coffee":
                order_items = [
                    "Vanilla Latte",
                    "Café Mocha",
                    "Caramel Macchiato",
                    "Brown Sugar Shaken Espresso",
                    "Honey Cloud Latte",
                    "White Chocolate Mocha"
                ]

                selected_item = st.selectbox(
                    "Choose an Item",
                    order_items,
                    key="coffee_order_item"
                )

                price = 6.00
                st.write(f"Price: ${price:.2f}")
            elif order_category == "Enchanted Signatures":
                order_items = [
                    "Enchanted Lavender Latte",
                    "Rose Vanilla Dream",
                    "Toasted Marshmallow Latte"
                ]

                selected_item = st.selectbox(
                    "Choose an Item",
                    order_items,
                    key="signature_order_item"
                )

                price = 8.00
                st.write(f"Price: ${price:.2f}")
            elif order_category == "Matcha Bar":
                order_items = [
                    "Lavender Matcha Latte",
                    "Strawberry Matcha Latte",
                    "Vanilla Cloud Matcha"
                ]

                selected_item = st.selectbox(
                    "Choose an Item",
                    order_items,
                    key="matcha_order_item"
                )

                price = 6.00
                st.write(f"Price: ${price:.2f}")
            elif order_category == "Teas & Refreshers":
                order_items = [
                    "Berry Hibiscus Tea",
                    "Peach Iced Tea",
                    "Lemon Mint Tea",
                    "Strawberry Açaí Refresher",
                    "Mango Passionfruit Refresher",
                    "Sparkling Blueberry Lemonade"
                ]

                selected_item = st.selectbox(
                    "Choose an Item",
                    order_items,
                    key="tea_order_item"
                )

                price = 5.00
                st.write(f"Price: ${price:.2f}")
            elif order_category == "Pastries & Desserts":
                order_items = [
                    "Chocolate Croissant",
                    "Blueberry Muffin",
                    "Cinnamon Roll",
                    "Chocolate Chip Cookie",
                    "Tiramisu",
                    "Raspberry Danish"
                ]

                selected_item = st.selectbox(
                    "Choose an Item",
                    order_items,
                    key="pastry_order_item"
                )

                price = 3.00
                st.write(f"Price: ${price:.2f}")
            if order_category in ["Coffee", "Enchanted Signatures", "Matcha Bar"]:
                temperature = st.segmented_control(
                    "Temperature",
                    ["Hot", "Iced"],
                    default="Hot",
                    key="drink_temperature"
                )

            elif order_category == "Teas & Refreshers":
                if selected_item in [
                    "Berry Hibiscus Tea",
                    "Peach Iced Tea",
                    "Lemon Mint Tea"
                ]:
                    temperature = st.segmented_control(
                        "Temperature",
                        ["Hot", "Iced"],
                        default="Hot",
                        key="tea_temperature"
                    )
                else:
                    temperature = "Iced"
                    st.caption("Served iced")
            if order_category in ["Coffee", "Enchanted Signatures", "Matcha Bar"]:
                milk_choice = st.segmented_control(
                    "Choose Your Milk",
                    ["2% Milk", "Oat Milk", "Almond Milk"],
                    default="2% Milk",
                    key="milk_choice"
                )

                st.caption("All milk options included at no additional charge.")
            quantity = st.number_input(
                "Quantity",
                min_value=1,
                max_value=20,
                value=1,
                step=1,
                key="order_quantity"
            )
            if st.button("🛒 Add to Cart", use_container_width=True):
                st.session_state.cart.append({
                    "item": selected_item,
                    "price": price,
                    "temperature": temperature if order_category != "Pastries & Desserts" else None,
                    "milk": milk_choice if order_category in ["Coffee", "Enchanted Signatures",
                                                              "Matcha Bar"] else "None",
                    "quantity": quantity
                })
                st.success("Item added to cart!")

    with order_right:
        if "order_confirmation" in st.session_state:
            st.success(st.session_state.order_confirmation)
            del st.session_state.order_confirmation
        if "last_order" in st.session_state:
            order = st.session_state.last_order

            with st.container(border=True):
                st.markdown("### Order Summary")
                st.write(f"**Pickup Name:** {order['name']}")

                for item in order["items"]:
                    st.write(f"**{item['quantity']} × {item['item']}**")

                    if item.get("temperature"):
                        st.caption(f"Temperature: {item['temperature']}")

                    if item.get("milk") and item["milk"] != "None":
                        st.caption(f"Milk: {item['milk']}")

                    st.write(f"Price: ${item['price'] * item['quantity']:.2f}")

                st.divider()
                st.markdown(f"**Total: ${order['total']:.2f}**")
                st.caption("Pickup Status: Preparing your order")
        with st.container(border=True, key="cart_card"):
            st.markdown("### 🛒 Your Cart")
            if st.session_state.cart:
                for index, cart_item in enumerate(st.session_state.cart):
                    st.write(f"**{cart_item['quantity']} × {cart_item['item']}**")

                    if cart_item["temperature"]:
                        st.caption(f"Temperature: {cart_item['temperature']}")

                    if cart_item["milk"] != "None":
                        st.caption(f"Milk: {cart_item['milk']}")

                    st.write(f"Price: ${cart_item['price'] * cart_item['quantity']:.2f}")
                    if st.button("Remove", key=f"remove_{index}"):
                        st.session_state.cart.pop(index)
                        st.rerun()
                subtotal = sum(
                    item["price"] * item["quantity"]
                    for item in st.session_state.cart
                )

                st.divider()
                st.markdown(f"**Subtotal: ${subtotal:.2f}**")
                st.divider()
                st.markdown("#### Checkout")
                customer_name = st.text_input(
                    "Name for Pickup",
                    placeholder="Enter your full name",
                    key="checkout_name"
                )
                if st.button("Place Order", key="place_order", use_container_width=True):
                    if not customer_name.strip():
                        st.warning("Please enter your name before placing your order.")
                    else:
                        customer_email = st.session_state.get("logged_in_user")

                        points_earned = int(subtotal) if customer_email else 0

                        order_date = datetime.now(
                            ZoneInfo("America/Detroit")
                        ).strftime("%Y-%m-%d %H:%M:%S")

                        with sqlite3.connect(DB_PATH) as conn:
                            cursor = conn.execute(
                                """
                                INSERT INTO orders
                                (customer_email, customer_name,
                                 order_date, items, total,
                                 points_earned, status)
                                VALUES (?, ?, ?, ?, ?, ?, ?)
                                """,
                                (
                                    customer_email,
                                    customer_name.strip(),
                                    order_date,
                                    json.dumps(st.session_state.cart),
                                    subtotal,
                                    points_earned,
                                    "Preparing"
                                )
                            )

                            order_id = cursor.lastrowid

                            if customer_email:
                                conn.execute(
                                    """
                                    UPDATE accounts
                                    SET points = points + ?
                                    WHERE email = ?
                                    """,
                                    (points_earned, customer_email)
                                )

                            conn.commit()

                        st.session_state.last_order = {
                            "name": customer_name.strip(),
                            "items": [item.copy() for item in st.session_state.cart],
                            "total": subtotal
                        }
                        st.session_state.cart = []
                        st.session_state.order_confirmation = f"Thank you, {customer_name}! Your order has been placed successfully."
                        st.rerun()

            else:
                st.write("Your cart is currently empty.")

elif page == "My Account":
    if "accounts" not in st.session_state:
        st.session_state.accounts = {}

    if "logged_in_user" not in st.session_state:
        st.session_state.logged_in_user = None
    st.markdown(
        """
        <div style="text-align:center; margin-bottom:30px;">
            <span style="
                display:inline-block;
                background-color:#65496C;
                color:#FAF7F2;
                font-family:'Allura', cursive;
                font-size:52px;
                padding:5px 35px;
                border-radius:12px;
            ">
                My Account
            </span>
            <p style="
                color:#4B342B;
                font-size:16px;
                margin-top:15px;
            ">
                A little more magic with every visit.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    if st.session_state.logged_in_user is None:
        left_margin, login_col, register_col, right_margin = st.columns(
            [0.2, 1, 1, 0.2], gap="large"
        )

        with login_col:
            with st.container(border=True, key="login_card"):
                st.markdown("### Welcome Back")
                st.write("Sign in to your account.")

                login_email = st.text_input(
                    "Email Address",
                    placeholder="Enter your email",
                    key="login_email"
                )

                login_password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password",
                    key="login_password"
                )

                if st.button("Log In", key="login_button",
                             use_container_width=True):

                    import hashlib
                    import hmac

                    email = login_email.strip().lower()

                    if not email or not login_password:
                        st.warning("Please enter your email and password.")
                    elif get_account(email) is None:
                        st.error("Incorrect email or password.")
                    else:
                        account = get_account(email)

                        password_hash = hashlib.pbkdf2_hmac(
                            "sha256",
                            login_password.encode(),
                            bytes.fromhex(account["salt"]),
                            600000
                        ).hex()

                        if hmac.compare_digest(
                                password_hash, account["password_hash"]
                        ):
                            st.session_state.logged_in_user = email
                            st.rerun()

                        else:
                            st.error("Incorrect email or password.")

        with register_col:
            with st.container(border=True, key="register_card"):
                st.markdown("### Join the Magic")
                st.write("Create your Enchanted account.")

                register_name = st.text_input(
                    "Full Name",
                    placeholder="Enter your full name",
                    key="register_name"
                )

                register_email = st.text_input(
                    "Email Address",
                    placeholder="Enter your email",
                    key="register_email"
                )

                register_password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Create a password",
                    key="register_password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password",
                    placeholder="Confirm your password",
                    key="confirm_password"
                )

                if st.button("Create Account", key="register_button",
                             use_container_width=True):

                    email = register_email.strip().lower()

                    if not all([register_name.strip(), email,
                                register_password, confirm_password]):
                        st.warning("Please complete all fields.")

                    elif "@" not in email or "." not in email.split("@")[-1]:
                        st.warning("Please enter a valid email address.")
                    elif get_account(email) is not None:
                        st.warning("An account with this email already exists.")

                    elif len(register_password) < 8:
                        st.warning("Password must be at least 8 characters.")

                    elif register_password != confirm_password:
                        st.warning("Passwords do not match.")

                    else:
                        import hashlib
                        import secrets

                        salt = secrets.token_hex(16)
                        password_hash = hashlib.pbkdf2_hmac(
                            "sha256",
                            register_password.encode(),
                            bytes.fromhex(salt),
                            600000
                        ).hex()

                        with sqlite3.connect(DB_PATH) as conn:
                            conn.execute(
                                """
                                INSERT INTO accounts
                                (email, name, password_hash, salt, points)
                                VALUES (?, ?, ?, ?, ?)
                                """,
                                (email, register_name.strip(), password_hash, salt, 0)
                            )
                            conn.commit()

                        st.success("Account created successfully! You can now log in.")
    else:
        account = get_account(st.session_state.logged_in_user)
        account["order_history"] = get_order_history(st.session_state.logged_in_user)

        st.markdown(
            f"""
            <div style="text-align:center; margin-bottom:25px;">
                <h2 style="color:#65496C; font-size:30px;">
                    Welcome back, {__import__('html').escape(account['name'])}!
                </h2>
                <p style="color:#4B342B; font-size:16px;">
                    Your little corner of Enchanted.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        left_margin, dashboard_col, right_margin = st.columns(
            [0.2, 2, 0.2]
        )

        with dashboard_col:
            profile_col, rewards_col = st.columns(2, gap="large")

            with profile_col:
                with st.container(border=True, key="profile_card"):
                    st.markdown("### My Profile")
                    st.write("**Full Name**")
                    st.write(account["name"])
                    st.write("**Email Address**")
                    st.write(account["email"])

            with rewards_col:
                with st.container(border=True, key="rewards_card"):
                    st.markdown("### Enchanted Rewards")

                    points = account["points"]

                    st.markdown(f"## {points} points")
                    st.progress(min(points / 100, 1.0))

                    if points < 100:
                        st.write(f"{100 - points} more points until your next reward!")
                    else:
                        st.success("You've earned a free drink!")

            with st.container(border=True, key="history_card"):
                st.markdown("### Order History")

                if not account["order_history"]:
                    st.write("You haven't placed any orders yet.")

                else:
                    for order in account["order_history"]:
                        formatted_date = datetime.strptime(
                            order["order_date"], "%Y-%m-%d %H:%M:%S"
                        ).strftime("%B %d, %Y at %I:%M %p")

                        with st.expander(
                                f"Order #{order['order_id']} — "
                                f"{formatted_date} — ${order['total']:.2f}"
                        ):
                            items = json.loads(order["items"])

                            for item in items:
                                st.write(f"**{item['quantity']} × {item['item']}**")

                                if item.get("temperature"):
                                    st.caption(f"Temperature: {item['temperature']}")

                                if item.get("milk") not in [None, "", "None"]:
                                    st.caption(f"Milk: {item['milk']}")

                            st.divider()
                            st.markdown(f"**Total: ${order['total']:.2f}**")
                            st.write(f"Points earned: +{order['points_earned']}")
                            st.caption(f"Order Status: {order['status']}")

            if st.button("Log Out", key="logout_button"):
                st.session_state.logged_in_user = None
                st.rerun()
elif page == "Find Your Perfect Sip":
    st.markdown(
        """
        <div style="text-align:center; margin-bottom:30px;">
            <span style="
                display:inline-block;
                background-color:#65496C;
                color:#FAF7F2;
                font-family:'Allura', cursive;
                font-size:52px;
                padding:5px 35px;
                border-radius:12px;
            ">
                Find Your Perfect Sip
            </span>
            <p style="
                color:#4B342B;
                font-size:16px;
                margin-top:15px;
            ">
                A little magic, made just for you.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.markdown(
        """
        <style>
        .st-key-sip_q1,
        .st-key-sip_q2,
        .st-key-sip_q3,
        .st-key-sip_q4,
        .st-key-sip_q5 {
            background-color: #F5EDE7 !important;
            border: 1px solid #DCC9D0 !important;
            border-radius: 14px !important;
            padding: 18px !important;
        }

        .st-key-sip_quiz [data-testid="stWidgetLabel"],
.st-key-sip_quiz [data-testid="stWidgetLabel"] * {
    color: #65496C !important;
    font-size: 20px !important;
    font-weight: 700 !important;
}

        .st-key-sip_quiz label[data-baseweb="radio"] p {
            color: #4B342B !important;
            font-size: 16px !important;
        }

        .st-key-sip_quiz label[data-baseweb="radio"] > div:first-child {
            border-color: #65496C !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    left_space, quiz_col, right_space = st.columns([1, 3, 1])

    with quiz_col, st.container(key="sip_quiz"):

        with st.container(border=True, key="sip_q1"):
            drink_preference = st.radio(
                "1. What are you in the mood for?",
                ["Coffee", "Matcha", "Tea or refresher", "Surprise me"],
                index=None
            )

        with st.container(border=True, key="sip_q2"):
            sip_temperature = st.radio(
                "2. How do you like your drinks?",
                ["Hot", "Iced", "Either"],
                index=None
            )

        with st.container(border=True, key="sip_q3"):
            sweetness = st.radio(
                "3. How sweet do you like your drinks?",
                ["Not too sweet", "Lightly sweet", "Extra sweet"],
                index=None
            )

        with st.container(border=True, key="sip_q4"):
            flavor = st.radio(
                "4. What flavor sounds most appealing?",
                [
                    "Classic & comforting",
                    "Floral & delicate",
                    "Fruity & refreshing",
                    "Rich & indulgent"
                ],
                index=None
            )

        with st.container(border=True, key="sip_q5"):
            ingredient = st.radio(
                "5. Which ingredient catches your attention?",
                [
                    "Vanilla, chocolate or caramel",
                    "Lavender or rose",
                    "Berries or tropical fruits",
                    "Honey or brown sugar",
                    "Surprise me"
                ],
                index=None
            )
        pastry_pairings = {
            "Vanilla Latte": "Chocolate Croissant",
            "Café Mocha": "Tiramisu",
            "Caramel Macchiato": "Cinnamon Roll",
            "Brown Sugar Shaken Espresso": "Cinnamon Roll",
            "Honey Cloud Latte": "Blueberry Muffin",
            "White Chocolate Mocha": "Raspberry Danish",
            "Enchanted Lavender Latte": "Raspberry Danish",
            "Rose Vanilla Dream": "Raspberry Danish",
            "Toasted Marshmallow Latte": "Chocolate Chip Cookie",
            "Lavender Matcha Latte": "Blueberry Muffin",
            "Strawberry Matcha Latte": "Raspberry Danish",
            "Vanilla Cloud Matcha": "Chocolate Croissant",
            "Berry Hibiscus Tea": "Raspberry Danish",
            "Peach Iced Tea": "Blueberry Muffin",
            "Lemon Mint Tea": "Chocolate Croissant",
            "Strawberry Açaí Refresher": "Raspberry Danish",
            "Mango Passionfruit Refresher": "Blueberry Muffin",
            "Sparkling Blueberry Lemonade": "Blueberry Muffin"
        }
        drink_profiles = {
            "Vanilla Latte": (
                "Coffee", ["Hot", "Iced"], "Lightly sweet",
                "Classic & comforting", "Vanilla, chocolate or caramel"
            ),
            "Café Mocha": (
                "Coffee", ["Hot", "Iced"], "Extra sweet",
                "Rich & indulgent", "Vanilla, chocolate or caramel"
            ),
            "Caramel Macchiato": (
                "Coffee", ["Hot", "Iced"], "Extra sweet",
                "Classic & comforting", "Vanilla, chocolate or caramel"
            ),
            "Brown Sugar Shaken Espresso": (
                "Coffee", ["Iced"], "Lightly sweet",
                "Classic & comforting", "Honey or brown sugar"
            ),
            "Honey Cloud Latte": (
                "Coffee", ["Hot", "Iced"], "Lightly sweet",
                "Classic & comforting", "Honey or brown sugar"
            ),
            "White Chocolate Mocha": (
                "Coffee", ["Hot", "Iced"], "Extra sweet",
                "Rich & indulgent", "Vanilla, chocolate or caramel"
            ),
            "Enchanted Lavender Latte": (
                "Coffee", ["Hot", "Iced"], "Lightly sweet",
                "Floral & delicate", "Lavender or rose"
            ),
            "Rose Vanilla Dream": (
                "Coffee", ["Hot", "Iced"], "Extra sweet",
                "Floral & delicate", "Lavender or rose"
            ),
            "Toasted Marshmallow Latte": (
                "Coffee", ["Hot", "Iced"], "Extra sweet",
                "Rich & indulgent", "Vanilla, chocolate or caramel"
            ),
            "Lavender Matcha Latte": (
                "Matcha", ["Hot", "Iced"], "Lightly sweet",
                "Floral & delicate", "Lavender or rose"
            ),
            "Strawberry Matcha Latte": (
                "Matcha", ["Iced"], "Extra sweet",
                "Fruity & refreshing", "Berries or tropical fruits"
            ),
            "Vanilla Cloud Matcha": (
                "Matcha", ["Hot", "Iced"], "Lightly sweet",
                "Classic & comforting", "Vanilla, chocolate or caramel"
            ),
            "Berry Hibiscus Tea": (
                "Tea or refresher", ["Hot", "Iced"], "Not too sweet",
                "Floral & delicate", "Berries or tropical fruits"
            ),
            "Peach Iced Tea": (
                "Tea or refresher", ["Iced"], "Lightly sweet",
                "Fruity & refreshing", "Berries or tropical fruits"
            ),
            "Lemon Mint Tea": (
                "Tea or refresher", ["Hot", "Iced"], "Not too sweet",
                "Fruity & refreshing", None
            ),
            "Strawberry Açaí Refresher": (
                "Tea or refresher", ["Iced"], "Extra sweet",
                "Fruity & refreshing", "Berries or tropical fruits"
            ),
            "Mango Passionfruit Refresher": (
                "Tea or refresher", ["Iced"], "Extra sweet",
                "Fruity & refreshing", "Berries or tropical fruits"
            ),
            "Sparkling Blueberry Lemonade": (
                "Tea or refresher", ["Iced"], "Lightly sweet",
                "Fruity & refreshing", "Berries or tropical fruits"
            )
        }
        sip_menu_details = {
            "Vanilla Latte": (
                "Vanilla Latte with Orchid and Beans-4.png",
                "Smooth espresso, creamy milk, and sweet vanilla.",
                6
            ),
            "Café Mocha": (
                "midnight_mocha.png",
                "Rich espresso blended with chocolate and creamy milk.",
                6
            ),
            "Caramel Macchiato": (
                "Caramel Macchiato Still Life-2.png",
                "Espresso layered with vanilla milk and caramel drizzle.",
                6
            ),
            "Brown Sugar Shaken Espresso": (
                "Brown Sugar Espresso with Lavender Accents-6.png",
                "Espresso shaken with brown sugar and ice.",
                6
            ),
            "Honey Cloud Latte": (
                "honey_cloud_latte.png",
                "Espresso with honey-infused milk and soft, creamy foam.",
                6
            ),
            "White Chocolate Mocha": (
                "Iced White Mocha with Whipped Cream-5.png",
                "Espresso blended with white chocolate and creamy milk.",
                6
            ),
            "Enchanted Lavender Latte": (
                "Lavender Latte on Mauve Surface.png",
                "Smooth espresso blended with creamy milk and delicate lavender.",
                8
            ),
            "Rose Vanilla Dream": (
                "Rose Swirl Iced Latte.png",
                "A dreamy blend of fragrant rose, sweet vanilla, creamy milk, and espresso.",
                8
            ),
            "Toasted Marshmallow Latte": (
                "toasted_marshmallow_latte.png",
                "Rich espresso with toasted marshmallow sweetness, creamy milk, and a fluffy marshmallow topping.",
                8
            ),
            "Lavender Matcha Latte": (
                "Lavender Matcha on Marble-4.png",
                "Earthy matcha blended with delicate lavender and creamy milk.",
                6
            ),
            "Strawberry Matcha Latte": (
                "Strawberry Matcha Latte Still Life-3.png",
                "Smooth matcha layered with sweet strawberry purée and creamy milk.",
                6
            ),
            "Vanilla Cloud Matcha": (
                "Vanilla Matcha Latte Still Life-5.png",
                "Smooth matcha with sweet vanilla milk and fluffy vanilla cold foam.",
                6
            ),
            "Berry Hibiscus Tea": (
                "Berry Hibiscus Iced Tea Still Life-4.png",
                "A vibrant herbal tea infused with hibiscus and sweet mixed berries.",
                5
            ),
            "Peach Iced Tea": (
                "Iced Peach Tea with Mint and Blossoms-3.png",
                "Refreshing black tea infused with juicy peach flavor.",
                5
            ),
            "Lemon Mint Tea": (
                "Steaming Mint Lemon Tea Still Life-5.png",
                "A refreshing blend of zesty lemon and aromatic mint.",
                5
            ),
            "Strawberry Açaí Refresher": (
                "Strawberry Ice Drink with Flowers-1.png",
                "A fruity blend of sweet strawberry and açaí flavors served over ice.",
                5
            ),
            "Mango Passionfruit Refresher": (
                "Mango Passionfruit Drink with Fresh Garnishes-2.png",
                "Tropical mango and tangy passionfruit blended into a refreshing iced drink.",
                5
            ),
            "Sparkling Blueberry Lemonade": (
                "Sparkling Blueberry Lemonade with Mint.png",
                "Sweet blueberries, tangy lemonade, and sparkling water.",
                5
            ),
            "Chocolate Croissant": (
                "Chocolate Croissant Café Delight-2.png",
                "A golden, flaky croissant filled with rich, melted chocolate.",
                3
            ),
            "Blueberry Muffin": (
                "Golden Blueberry Muffin Close-Up-3.png",
                "A soft, buttery muffin bursting with juicy blueberries.",
                3
            ),
            "Cinnamon Roll": (
                "Glazed Cinnamon Roll on Mauve Plate-6.png",
                "A soft cinnamon-swirled pastry topped with sweet cream cheese icing.",
                3
            ),
            "Chocolate Chip Cookie": (
                "Salted Chocolate Chip Cookie on Ceramic Plate-4.png",
                "A soft-baked cookie with rich chocolate chips and golden edges.",
                3
            ),
            "Tiramisu": (
                "Cocoa-Dusted Tiramisu Slice-5.png",
                "Layers of espresso-soaked sponge and creamy mascarpone, finished with cocoa powder.",
                3
            ),
            "Raspberry Danish": (
                "Raspberry Danish with Cream Filling-1.png",
                "A buttery, flaky Danish pastry filled with sweet-tart raspberries.",
                3
            )
        }
        reveal_sip = st.button(
            "✧ Reveal My Perfect Sip ✧",
            use_container_width=True,
            key="reveal_sip"
        )
        if reveal_sip:
            if None in [
                drink_preference,
                sip_temperature,
                sweetness,
                flavor,
                ingredient
            ]:
                st.warning("Please answer all five questions to reveal your perfect sip.")
            else:
                scores = {}

                for drink, profile in drink_profiles.items():
                    category, temperatures, sweet, taste, main_ingredient = profile

                    if sip_temperature != "Either" and sip_temperature not in temperatures:
                        continue

                    if drink_preference != "Surprise me" and drink_preference != category:
                        continue

                    score = 0

                    if drink_preference == category:
                        score += 5

                    if sip_temperature in temperatures:
                        score += 3

                    if sweetness == sweet:
                        score += 2

                    if flavor == taste:
                        score += 3

                    if ingredient == main_ingredient:
                        score += 4

                    scores[drink] = score

                best_drink = max(scores, key=scores.get)
                best_pastry = pastry_pairings[best_drink]
                st.session_state.sip_result = {
                    "drink": best_drink,
                    "pastry": best_pastry,
                    "temperature": sip_temperature
                }

        if "sip_result" in st.session_state:
            best_drink = st.session_state.sip_result["drink"]
            best_pastry = st.session_state.sip_result["pastry"]
            drink_image, drink_description, drink_price = sip_menu_details[best_drink]
            pastry_image, pastry_description, pastry_price = sip_menu_details[best_pastry]

            st.markdown(
                """
                <h2 style="
                    text-align:center;
                    color:#65496C;
                    font-family:'Allura', cursive;
                    font-size:48px;
                    margin-top:25px;
                ">
                    Your Perfect Sip Awaits!
                </h2>
                """,
                unsafe_allow_html=True
            )

            result_col1, result_col2 = st.columns(2)

            with result_col1:
                with st.container(border=True, key="sip_result_drink"):
                    st.markdown("#### Your Perfect Sip")
                    st.image(
                        f"menu_images/{drink_image}",
                        use_container_width=True
                    )
                    st.markdown(f"**{best_drink}**")
                    st.write(drink_description)
                    st.markdown(f"**${drink_price:.2f}**")

            with result_col2:
                with st.container(border=True, key="sip_result_pastry"):
                    st.markdown("#### Your Perfect Pairing")
                    st.image(
                        f"menu_images/{pastry_image}",
                        use_container_width=True
                    )
                    st.markdown(f"**{best_pastry}**")
                    st.write(pastry_description)
                    st.markdown(f"**${pastry_price:.2f}**")

            st.markdown(
                f"""
                <h3 style="text-align:center; color:#65496C;">
                    Perfect Pair Total: ${drink_price + pastry_price:.2f}
                </h3>
                """,
                unsafe_allow_html=True
            )

            st.markdown("#### Customize Your Perfect Sip")

            available_temperatures = drink_profiles[best_drink][1]
            preferred_temperature = st.session_state.sip_result["temperature"]

            selected_temperature = st.radio(
                "Temperature",
                available_temperatures,
                index=available_temperatures.index(preferred_temperature)
                if preferred_temperature in available_temperatures else 0,
                horizontal=True,
                key="sip_order_temperature"
            )

            if drink_profiles[best_drink][0] in ["Coffee", "Matcha"]:
                selected_milk = st.radio(
                    "Choose Your Milk",
                    ["2% Milk", "Oat Milk", "Almond Milk"],
                    horizontal=True,
                    key="sip_order_milk"
                )
            else:
                selected_milk = "None"

            order_pair = st.button(
                "Order My Perfect Pair",
                use_container_width=True,
                key="sip_order_pair"
            )

            order_drink = st.button(
                "Order Just My Drink",
                use_container_width=True,
                key="sip_order_drink"
            )

            if order_pair or order_drink:
                if "cart" not in st.session_state:
                    st.session_state.cart = []

                st.session_state.cart.append({
                    "item": best_drink,
                    "price": drink_price,
                    "temperature": selected_temperature,
                    "milk": selected_milk,
                    "quantity": 1
                })

                if order_pair:
                    st.session_state.cart.append({
                        "item": best_pastry,
                        "price": pastry_price,
                        "temperature": None,
                        "milk": "None",
                        "quantity": 1
                    })

                st.success("Added to your cart! Visit Order Online to complete your order.")
elif page == "Reserve a Table":
    st.markdown(
        """
        <div style="text-align:center; margin-bottom:30px;">
            <span style="
                display:inline-block;
                background-color:#65496C;
                color:#FAF7F2;
                font-family:'Allura', cursive;
                font-size:52px;
                padding:5px 35px;
                border-radius:12px;
            ">
                Reserve a Table
            </span>
            <p style="
                color:#4B342B;
                font-size:16px;
                margin-top:15px;
            ">
                Save a little corner of magic just for you.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    left_margin, reservation_col, info_col, right_margin = st.columns(
        [0.2, 1.2, 1, 0.2], gap="large"
    )

    with reservation_col:
        with st.container(border=True, key="reservation_card"):
            st.markdown("### Make a Reservation")
            reservation_success = st.empty()
            reservation_status = st.empty()
            reservation_name = st.text_input(
                "Full Name",
                placeholder="Enter your full name",
                key="reservation_name"
            )

            reservation_email = st.text_input(
                "Email Address",
                placeholder="Enter your email",
                key="reservation_email"
            )

            reservation_phone = st.text_input(
                "Phone Number",
                placeholder="Enter your phone number",
                key="reservation_phone"
            )

            today = datetime.now(ZoneInfo("America/Detroit")).date()

            reservation_date = st.date_input(
                "Reservation Date",
                min_value=today,
                key="reservation_date"
            )

            weekday = reservation_date.weekday()

            if weekday <= 3:
                start_hour = 7
                end_hour = 17
            elif weekday == 4:
                start_hour = 7
                end_hour = 20
            else:
                start_hour = 10
                end_hour = 20

            now = datetime.now(ZoneInfo("America/Detroit"))

            available_times = [
                time(hour, minute)
                for hour in range(start_hour, end_hour + 1)
                for minute in [0, 30]
                if datetime.combine(
                    reservation_date,
                    time(hour, minute),
                    tzinfo=ZoneInfo("America/Detroit")
                ) > now
            ]

            reservation_time = st.selectbox(
                "Reservation Time",
                options=available_times,
                format_func=lambda t: t.strftime("%I:%M %p").lstrip("0"),
                key="reservation_time_dropdown"
            )

            if reservation_time is None:
                st.warning("No reservation times remaining. Please select another date.")
                st.stop()

            guest_count = st.selectbox(
                "Number of Guests",
                options=[1, 2, 3, 4, 5, 6],
                index=1,
                key="guest_count"
            )

            special_requests = st.text_area(
                "Special Requests (Optional)",
                placeholder="Let us know how we can make your visit special...",
                key="special_requests"
            )

            if st.button(
                    "Reserve My Table",
                    key="reserve_button",
                    use_container_width=True
            ):
                now = datetime.now(ZoneInfo("America/Detroit"))

                selected_datetime = datetime.combine(
                    reservation_date,
                    reservation_time,
                    tzinfo=ZoneInfo("America/Detroit")
                )

                weekday = reservation_date.weekday()

                if weekday <= 3:
                    opening_time = time(7, 0)
                    closing_time = time(17, 30)
                elif weekday == 4:
                    opening_time = time(7, 0)
                    closing_time = time(20, 30)
                else:
                    opening_time = time(10, 0)
                    closing_time = time(20, 30)

                if not all([
                    reservation_name.strip(),
                    reservation_email.strip(),
                    reservation_phone.strip()
                ]):
                    st.warning("Please complete all required fields.")

                elif "@" not in reservation_email or "." not in reservation_email.split("@")[-1]:
                    st.warning("Please enter a valid email address.")

                elif selected_datetime <= now:
                    st.warning("Please select a future date and time.")

                elif not opening_time <= reservation_time <= closing_time:
                    st.warning("Please select a time within our reservation hours.")

                else:
                    with sqlite3.connect(DB_PATH) as conn:
                        cursor = conn.execute(
                            """
                            INSERT INTO reservations
                            (customer_name, customer_email,
                             phone_number, reservation_date,
                             reservation_time, guests,
                             special_requests, status)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                reservation_name.strip(),
                                reservation_email.strip().lower(),
                                reservation_phone.strip(),
                                reservation_date.isoformat(),
                                reservation_time.strftime("%H:%M"),
                                guest_count,
                                special_requests.strip(),
                                "Pending"
                            )
                        )

                        reservation_id = cursor.lastrowid
                        conn.commit()

                    reservation_success.success(
                        f"Thank you, {reservation_name}! "
                        f"Your reservation request #{reservation_id} "
                        "has been successfully submitted."
                    )
                    reservation_status.info("Reservation Status: Pending Confirmation")
    with info_col:
        with st.container(border=True, key="reservation_info_card"):
            st.markdown("### Reservation Information")

            st.write("Enjoy a cozy moment at Enchanted Coffee House.")

            st.markdown("**Reservation Details**")
            st.write("• Reservations for 1–6 guests")
            st.write("• 90-minute seating duration")
            st.write("• Walk-ins are always welcome")

            st.divider()

            st.markdown("### Business Hours")

            st.markdown("**Monday – Thursday**")
            st.write("7:00 AM – 7:00 PM")

            st.markdown("**Friday**")
            st.write("7:00 AM – 10:00 PM")

            st.markdown("**Saturday – Sunday**")
            st.write("10:00 AM – 10:00 PM")

            st.divider()

            st.markdown("*We look forward to making your visit a little magical.*")
elif page == "Contact & Feedback":
    st.markdown(
        """
        <div style="text-align:center; margin-bottom:30px;">
            <span style="
                display:inline-block;
                background-color:#65496C;
                color:#FAF7F2;
                font-family:'Allura', cursive;
                font-size:52px;
                padding:5px 35px;
                border-radius:12px;
            ">
                Contact & Feedback
            </span>
            <p style="
                color:#4B342B;
                font-size:16px;
                margin-top:15px;
            ">
                We'd love to hear from you.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    left_margin, contact_col, feedback_col, right_margin = st.columns(
        [0.2, 1, 1.2, 0.2], gap="large"
    )

    with contact_col:
        with st.container(border=True, key="contact_card"):
            st.markdown("### Get in Touch")

            st.write("Have a question? We're here to help.")

            st.divider()

            st.markdown("**📍 Our Location**")
            st.write("19000 Hubbard Drive")
            st.write("Fairlane Center South")
            st.write("Dearborn, MI 48126")

            st.divider()

            st.markdown("**✉ Email Us**")
            st.write("hello@enchantedcoffee.example")

            st.divider()

            st.markdown("**☎ Call Us**")
            st.write("(313) 123-4567")

            st.divider()

            st.markdown("*Every conversation begins with a little magic.*")
    with feedback_col:
        with st.container(border=True, key="feedback_card"):
            st.markdown("### Share Your Experience")

            st.write("Your feedback helps us make every visit a little more magical.")

            feedback_name = st.text_input(
                "Full Name",
                placeholder="Enter your full name",
                key="feedback_name"
            )

            feedback_email = st.text_input(
                "Email Address",
                placeholder="Enter your email",
                key="feedback_email"
            )
            st.markdown("**How was your experience?**")
            feedback_rating = st.feedback(
                "stars",
                key="feedback_rating"
            )

            feedback_comments = st.text_area(
                "Comments & Suggestions",
                placeholder="Tell us about your experience...",
                height=150,
                key="feedback_comments"
            )

            if st.button(
                "Submit Feedback",
                key="submit_feedback",
                use_container_width=True
            ):
                if not feedback_name.strip() or not feedback_email.strip():
                    st.warning("Please enter your name and email address.")

                elif "@" not in feedback_email or "." not in feedback_email.split("@")[-1]:
                    st.warning("Please enter a valid email address.")

                elif feedback_rating is None:
                    st.warning("Please select a star rating.")

                else:
                    submission_date = datetime.now(
                        ZoneInfo("America/Detroit")
                    ).strftime("%Y-%m-%d %H:%M:%S")

                    with sqlite3.connect(DB_PATH) as conn:
                        conn.execute("""
                            INSERT INTO feedback
                            (customer_name, customer_email, rating,
                             comments, submission_date)
                            VALUES (?, ?, ?, ?, ?)
                        """, (
                            feedback_name.strip(),
                            feedback_email.strip().lower(),
                            feedback_rating + 1,
                            feedback_comments.strip(),
                            submission_date
                        ))
                        conn.commit()

                    st.success("Thank you for sharing your experience with us!")

