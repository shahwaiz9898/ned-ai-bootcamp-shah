"""Streamlit 08: Simple "Add to Cart" product table (one file, no helpers).

Run (from the ned-ai-bootcamp folder):
    streamlit run week1/day2/02_streamlit/08_add_to_cart.py
"""

import streamlit as st

st.title("🛒 Simple Shop")

# 1. Our products (a normal Python list of dictionaries)
PRODUCTS = [
    {"id": 1, "name": "Pen", "price": 50},
    {"id": 2, "name": "Notebook", "price": 200},
    {"id": 3, "name": "Bag", "price": 1500},
    {"id": 4, "name": "Water Bottle", "price": 800},
]

# 2. The cart is stored in session_state so it is remembered between clicks.
#    It is a dictionary: {product_id: quantity}
if "cart" not in st.session_state:
    st.session_state.cart = {}

# 3. Show the product table with an "Add to Cart" button on each row
st.subheader("Products")

for product in PRODUCTS:
    col1, col2, col3 = st.columns([3, 2, 2])
    col1.write(product["name"])
    col2.write(f"Rs {product['price']}")

    # Each button needs a unique key, so we use the product id
    if col3.button("Add to Cart", key=f"add_{product['id']}"):
        pid = product["id"]
        st.session_state.cart[pid] = st.session_state.cart.get(pid, 0) + 1
        st.toast(f"{product['name']} added!")

# 4. Show the cart
st.subheader("Your Cart")

if not st.session_state.cart:
    st.info("Your cart is empty.")
else:
    cart_rows = []
    total = 0

    for product in PRODUCTS:
        qty = st.session_state.cart.get(product["id"], 0)
        if qty > 0:
            subtotal = product["price"] * qty
            total += subtotal
            cart_rows.append(
                {
                    "Product": product["name"],
                    "Price": product["price"],
                    "Qty": qty,
                    "Subtotal": subtotal,
                }
            )

    st.table(cart_rows)
    st.success(f"Total: Rs {total}")

    if st.button("Clear Cart"):
        st.session_state.cart = {}
        st.rerun()
