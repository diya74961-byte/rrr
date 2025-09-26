import streamlit as st
import hashlib
import datetime
import qrcode
import io
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

# ---------------- Blockchain Logic ---------------- #

class Block:
    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = str(self.index) + str(self.timestamp) + str(self.data) + str(self.previous_hash)
        return hashlib.sha256(block_string.encode()).hexdigest()

class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, str(datetime.datetime.now()), {"msg": "Genesis Block"}, "0")

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, new_data):
        latest_block = self.get_latest_block()
        new_block = Block(len(self.chain), str(datetime.datetime.now()), new_data, latest_block.hash)
        self.chain.append(new_block)

    def verify_certificate(self, uid, name):
        for block in self.chain:
            if "UID" in block.data and block.data["UID"] == uid and block.data["Name"] == name:
                return True, block
        return False, None

# Initialize Blockchain
if "blockchain" not in st.session_state:
    st.session_state.blockchain = Blockchain()

# ---------------- Certificate PDF Generator ---------------- #

def generate_certificate(name, uid, course, block_hash):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4

    # Draw border
    c.setLineWidth(4)
    c.rect(30, 30, width-60, height-60)

    # CU Logo
    logo = ImageReader("Screenshot 2025-09-26 221419.png")
    c.drawImage(logo, width/2 - 50, height - 150, width=100, height=100, mask='auto')

    # Title
    c.setFont("Helvetica-Bold", 28)
    c.drawCentredString(width / 2, height - 180, "Certificate of Achievement")

    # Name + UID
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width / 2, height - 250, f"Presented to: {name} (UID: {uid})")

    # Course Info
    c.setFont("Helvetica", 16)
    c.drawCentredString(width / 2, height - 300, f"For successfully completing the course: {course}")

    # QR Code
    qr = qrcode.QRCode(version=1, box_size=6, border=2)
    qr.add_data(f"Name: {name}, UID: {uid}, BlockHash: {block_hash}")
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    qr_buffer = io.BytesIO()
    img.save(qr_buffer, format="PNG")
    qr_buffer.seek(0)
    qr_img = ImageReader(qr_buffer)
    c.drawImage(qr_img, width - 150, 50, width=100, height=100)

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer

# ---------------- Streamlit UI ---------------- #

st.set_page_config(page_title="Blockchain Certificate Verification", layout="wide")
st.title("🎓 Blockchain-based Certificate System - Chandigarh University")

tabs = st.tabs(["➕ Add Certificate", "🔗 Blockchain Viewer", "✅ Verify Certificate"])

# Tab 1 - Add Certificate
with tabs[0]:
    st.subheader("Add New Certificate")
    name = st.text_input("Student Name")
    uid = st.text_input("UID")
    course = st.text_input("Course Name")

    if st.button("Issue Certificate"):
        if name.strip() == "" or uid.strip() == "":
            st.error("⚠️ Name and UID are mandatory!")
        else:
            cert_data = {"Name": name, "UID": uid, "Course": course}
            st.session_state.blockchain.add_block(cert_data)
            block = st.session_state.blockchain.get_latest_block()
            pdf = generate_certificate(name, uid, course, block.hash)
            st.success("✅ Certificate issued and added to blockchain!")
            st.download_button("⬇️ Download Certificate", data=pdf, file_name=f"{name}_{uid}_certificate.pdf", mime="application/pdf")

# Tab 2 - Blockchain Viewer
with tabs[1]:
    st.subheader("Blockchain Records")
    for block in st.session_state.blockchain.chain:
        st.write(f"🔢 Block Index: {block.index}")
        st.write(f"⏰ Timestamp: {block.timestamp}")
        st.write(f"📄 Data: {block.data}")
        st.write(f"🔗 Prev Hash: {block.previous_hash}")
        st.write(f"🔐 Hash: {block.hash}")
        st.markdown("---")

# Tab 3 - Verify Certificate
with tabs[2]:
    st.subheader("Verify Certificate by UID & Name")
    v_name = st.text_input("Enter Name to Verify")
    v_uid = st.text_input("Enter UID to Verify")
    if st.button("Verify"):
        valid, block = st.session_state.blockchain.verify_certificate(v_uid, v_name)
        if valid:
            st.success("✅ Certificate is valid and found in Blockchain!")
            st.json(block.data)
        else:
            st.error("❌ Certificate not found!")