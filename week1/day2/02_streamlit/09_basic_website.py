"""Streamlit 09: A simple "website" page with common website parts (one file).

What's inside:
    1. Custom CSS (classes, ids, and st-key-... for widgets)
    2. Navbar (tabs)
    3. Hero banner
    4. Image slider / carousel (Prev / Next buttons)
    5. Value slider (st.slider)
    6. Cards (columns)
    7. Popups (dialog, popover, toast)
    8. FAQ (expanders)
    9. Contact form
    10. Sidebar
    11. Footer

Run (from the ned-ai-bootcamp folder):
    streamlit run week1/day2/02_streamlit/09_basic_website.py
"""

import streamlit as st

# Page settings (tab title, icon, full width). Must be the first st command.
st.set_page_config(page_title="My Website", page_icon="🌐", layout="wide")

# ---------------------------------------------------------------
# 1. CUSTOM CSS
#    .hero / .card / .slide / #footer  -> our own HTML classes and ids
#    .st-key-cta button                -> Streamlit button with key="cta"
# ---------------------------------------------------------------
st.markdown(
    """
<style>
.hero {
    background: linear-gradient(90deg, #4f46e5, #06b6d4);
    color: white;
    padding: 40px;
    border-radius: 12px;
    text-align: center;
}
.card {
    background: #f3f4f6;
    color: #111827;
    padding: 20px;
    border-radius: 10px;
    text-align: center;
}
.slide {
    color: white;
    height: 200px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 32px;
}
#footer {
    text-align: center;
    color: gray;
    padding: 20px;
}
.st-key-cta button {
    background: #16a34a;
    color: white;
}
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------
# 10. SIDEBAR
# ---------------------------------------------------------------
st.sidebar.title("🌐 My Website")
st.sidebar.write("Welcome! This is the sidebar.")
dark_text = st.sidebar.checkbox("Show a secret message")
if dark_text:
    st.sidebar.success("You found the secret! 🎉")


# ---------------------------------------------------------------
# 7a. POPUP (dialog): a function marked with @st.dialog opens as a popup
# ---------------------------------------------------------------
@st.dialog("Sign Up")
def signup_popup():
    email = st.text_input("Your email")
    if st.button("Join"):
        st.session_state.joined_email = email
        st.rerun()  # closes the popup


# ---------------------------------------------------------------
# 2. NAVBAR (tabs act like pages)
# ---------------------------------------------------------------
home, about, contact = st.tabs(["🏠 Home", "ℹ️ About", "📞 Contact"])

# =============================== HOME ===============================
with home:
    # 3. HERO BANNER
    st.markdown(
        """
<div class="hero">
    <h1>Welcome to My Website</h1>
    <p>Built 100% with Python and Streamlit</p>
</div>
""",
        unsafe_allow_html=True,
    )
    st.write("")

    # Call-to-action button (styled green using key="cta") opens the popup
    if st.button("Sign Up Now", key="cta"):
        signup_popup()

    if "joined_email" in st.session_state:
        st.success(f"Thanks for joining, {st.session_state.joined_email}!")

    # 4. IMAGE SLIDER / CAROUSEL
    st.header("🖼️ Slider")

    SLIDES = [
        {"text": "🍕 Slide 1: Pizza", "color": "#ef4444"},
        {"text": "🍔 Slide 2: Burger", "color": "#f59e0b"},
        {"text": "🍦 Slide 3: Ice Cream", "color": "#10b981"},
    ]

    if "slide" not in st.session_state:
        st.session_state.slide = 0

    left, middle, right = st.columns([1, 6, 1])
    if left.button("◀ Prev"):
        st.session_state.slide = (st.session_state.slide - 1) % len(SLIDES)
    if right.button("Next ▶"):
        st.session_state.slide = (st.session_state.slide + 1) % len(SLIDES)

    current = SLIDES[st.session_state.slide]
    middle.markdown(
        f'<div class="slide" style="background:{current["color"]};">{current["text"]}</div>',
        unsafe_allow_html=True,
    )
    middle.caption(f"Slide {st.session_state.slide + 1} of {len(SLIDES)}")

    # 5. VALUE SLIDER
    st.header("🎚️ Value Slider")
    budget = st.slider("Choose your budget (Rs)", 0, 10000, 2000, step=500)
    st.write(f"Your budget is **Rs {budget}**")

    # 6. CARDS
    st.header("⭐ Our Services")
    c1, c2, c3 = st.columns(3)
    c1.markdown('<div class="card"><h3>🚀 Fast</h3><p>Quick delivery</p></div>', unsafe_allow_html=True)
    c2.markdown('<div class="card"><h3>🔒 Safe</h3><p>Secure payments</p></div>', unsafe_allow_html=True)
    c3.markdown('<div class="card"><h3>💬 Support</h3><p>24/7 help</p></div>', unsafe_allow_html=True)

    # 7b. POPOVER (small popup box that opens on click)
    st.header("💡 Popups")
    col_a, col_b = st.columns(2)
    with col_a.popover("ℹ️ Click for info"):
        st.write("This is a **popover**: a small popup box.")
    # 7c. TOAST (small message in the corner)
    if col_b.button("🔔 Show notification"):
        st.toast("Hello! This is a toast notification.")

    # 8. FAQ
    st.header("❓ FAQ")
    with st.expander("What is this website?"):
        st.write("A demo of common website parts built with Streamlit.")
    with st.expander("Do I need HTML or CSS?"):
        st.write("No! Only Python. CSS is optional for extra styling.")

# =============================== ABOUT ===============================
with about:
    st.header("About Us")
    st.write("We are students learning to build web apps with Python. 🐍")
    st.progress(70, text="Course progress: 70%")
    st.metric(label="Happy Students", value="1,200", delta="+50 this week")

# =============================== CONTACT ===============================
with contact:
    # 9. CONTACT FORM
    st.header("Contact Us")
    with st.form("contact_form", clear_on_submit=True):
        name = st.text_input("Name")
        email = st.text_input("Email")
        topic = st.selectbox("Topic", ["General", "Support", "Feedback"])
        message = st.text_area("Message")
        sent = st.form_submit_button("Send")

    if sent:
        if not name or not email or not message:
            st.error("Please fill in all fields.")
        else:
            st.success(f"Thanks {name}! We got your message about '{topic}'.")
            st.balloons()

# ---------------------------------------------------------------
# 11. FOOTER
# ---------------------------------------------------------------
st.markdown("---")
st.markdown('<div id="footer">© 2026 My Website · Made with Streamlit</div>', unsafe_allow_html=True)
