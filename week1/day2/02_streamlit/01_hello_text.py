"""Streamlit 01 (START HERE): Basic text elements.

Run:
    streamlit run 01_hello_text.py               # from inside 02_streamlit/
    streamlit run 02_streamlit/01_hello_text.py  # from inside week1/day2/
"""

import streamlit as st

# st.title() displays the main heading of the application.
# st.write() displays text and other supported Python objects.
# Streamlit converts these function calls into elements displayed in the browser.
# streamlit run file_name.py starts the streamlit application.

st.title("Hello, Streamlit!")
st.header("1. Text Elements")
st.subheader("Write Python, get a web page")

st.write("Welcome to Streamlit. No HTML, CSS, or JavaScript required.")
st.markdown("You can use **bold**, *italic*, and `inline code` with Markdown.")
st.caption("Caption: great for small notes or timestamps.")

st.code(
    """
name = "Shahwaiz"
print("Hello", name)
""",
    language="python",
)
