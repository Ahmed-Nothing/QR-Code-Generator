import streamlit as st
import qrcode
from qrcode.constants import ERROR_CORRECT_H
from PIL import Image, ImageDraw
import requests
from io import BytesIO
from urllib.parse import urlparse

st.set_page_config(page_title="Smart QR Generator", page_icon="🔳")
st.title("🔳 Smart QR Code Generator")

# ---------------- SESSION STATE ----------------
if "qr_img" not in st.session_state:
    st.session_state.qr_img = None

# ---------------- FUNCTIONS ----------------
def fetch_favicon(url):
    try:
        parsed = urlparse(url)
        favicon_url = f"{parsed.scheme}://{parsed.netloc}/favicon.ico"
        r = requests.get(favicon_url, timeout=5)
        if r.status_code == 200:
            return Image.open(BytesIO(r.content)).convert("RGBA")
    except:
        pass
    return None


def make_circle(img, size):
    img = img.resize((size, size))
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, size, size), fill=255)
    img.putalpha(mask)
    return img


def generate_qr(url, color, logo):
    qr = qrcode.QRCode(
        error_correction=ERROR_CORRECT_H,
        box_size=10,
        border=4
    )
    qr.add_data(url)
    qr.make(fit=True)

    qr_img = qr.make_image(fill_color=color, back_color="white").convert("RGBA")

    if logo:
        qr_size = qr_img.size[0]
        logo_size = qr_size // 4
        logo = make_circle(logo, logo_size)

        pos = ((qr_size - logo_size) // 2, (qr_size - logo_size) // 2)
        qr_img.paste(logo, pos, logo)

    return qr_img

# ---------------- UI ----------------
url = st.text_input("Enter URL").strip()
qr_color = st.color_picker("Pick QR Color", "#000000")
uploaded_logo = st.file_uploader("Upload Logo (optional)", type=["png", "jpg", "jpeg"])

# ---------------- GENERATE ----------------
if st.button("Generate QR"):
    if url == "":
        st.warning("Please enter a URL")
    else:
        logo = None

        if uploaded_logo:
            logo = Image.open(uploaded_logo).convert("RGBA")
        else:
            logo = fetch_favicon(url)

        st.session_state.qr_img = generate_qr(url, qr_color, logo)
        st.success("QR Code Generated!")

# ---------------- DISPLAY & DOWNLOAD ----------------
if st.session_state.qr_img:
    st.image(st.session_state.qr_img, caption="Your QR Code")

    buffer = BytesIO()
    st.session_state.qr_img.save(buffer, format="PNG")

    st.download_button(
        label="⬇ Download QR Code",
        data=buffer.getvalue(),
        file_name="qr_code.png",
        mime="image/png"
    )
