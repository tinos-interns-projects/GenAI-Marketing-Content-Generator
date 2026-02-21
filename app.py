import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime
import logging
import bcrypt
import json
import time
import os
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

from database.db import (
    create_user,
    get_user_by_email,
    get_user_by_username,
    generate_and_store_otp,
    verify_otp as verify_otp_db,
    update_user_last_login,
    reset_password,
    save_generated_content,
    get_content_history,
    get_content_by_id,
    delete_content,
    delete_all_user_content,
    get_user_content_count,
    track_copy_action
)

from backend.email_service import send_otp_email
from backend.generator import generate_content
from backend.rag_engine import get_all_content_types
from backend.brand_tone import get_all_tones

# ==================================================
# PAGE CONFIG
# ==================================================
st.set_page_config(
    page_title="GenAI Marketing Content Generator",
    page_icon="✦",
    layout="wide"
)

# ==================================================
# LOGO HELPER FUNCTION
# ==================================================
def get_logo_base64():
    """Load and return the logo as base64 encoded string"""
    try:
        import base64
        logo_path = Path(__file__).parent / "Assets" / "logo.png"
        if logo_path.exists():
            with open(logo_path, "rb") as f:
                return base64.b64encode(f.read()).decode()
    except Exception as e:
        logger.warning(f"Could not load logo: {e}")
    return None

def render_logo(size="large"):
    """Render the logo with specified size"""
    logo_base64 = get_logo_base64()
    if logo_base64:
        if size == "large":
            width = "180px"
        elif size == "medium":
            width = "120px"
        else:
            width = "80px"
        
        return f'<img src="data:image/png;base64,{logo_base64}" alt="Logo" style="width: {width}; height: auto;">'
    return ""

# ==================================================
# MODERN GLASSMORPHISM UI CSS
# ==================================================
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

    /* Root Variables */
    :root {
        --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        --secondary-gradient: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        --accent-gradient: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        --dark-gradient: linear-gradient(135deg, #0c0c1e 0%, #1a1a3e 50%, #0c0c1e 100%);
        --glass-bg: rgba(255, 255, 255, 0.05);
        --glass-border: rgba(255, 255, 255, 0.1);
        --text-primary: #ffffff;
        --text-secondary: #a0aec0;
        --text-accent: #c4b5fd;
    }

    /* Global Styles */
    body {
        background: var(--dark-gradient);
        color: var(--text-primary);
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        min-height: 100vh;
    }

    /* Animated Background */
    .stApp {
        background: 
            radial-gradient(ellipse at 20% 20%, rgba(102, 126, 234, 0.15) 0%, transparent 50%),
            radial-gradient(ellipse at 80% 80%, rgba(118, 75, 162, 0.15) 0%, transparent 50%),
            radial-gradient(ellipse at 50% 50%, rgba(79, 172, 254, 0.08) 0%, transparent 70%),
            linear-gradient(135deg, #0c0c1e 0%, #1a1a3e 50%, #0c0c1e 100%);
        background-attachment: fixed;
    }

    /* Floating Orbs Animation */
    .stApp::before {
        content: '';
        position: fixed;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: 
            radial-gradient(circle at 20% 30%, rgba(102, 126, 234, 0.1) 0%, transparent 25%),
            radial-gradient(circle at 80% 70%, rgba(118, 75, 162, 0.1) 0%, transparent 25%);
        animation: floatOrbs 20s ease-in-out infinite;
        pointer-events: none;
        z-index: -1;
    }

    @keyframes floatOrbs {
        0%, 100% { transform: translate(0, 0) rotate(0deg); }
        25% { transform: translate(2%, 2%) rotate(5deg); }
        50% { transform: translate(0, 4%) rotate(0deg); }
        75% { transform: translate(-2%, 2%) rotate(-5deg); }
    }

    /* Container Styling */
    .block-container {
        max-width: 1400px;
        padding: 1.5rem 2rem;
    }

    /* Modern Header */
    .header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 2rem;
        padding: 1.25rem 1.5rem;
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 20px;
        box-shadow: 
            0 8px 32px rgba(0, 0, 0, 0.3),
            inset 0 1px 0 rgba(255, 255, 255, 0.05);
    }

    .header-left {
        display: flex;
        align-items: center;
        gap: 1.25rem;
    }

    .header-logo {
        display: flex;
        align-items: center;
        position: relative;
    }

    .header-logo::after {
        content: '';
        position: absolute;
        inset: -4px;
        background: var(--primary-gradient);
        border-radius: 20px;
        opacity: 0.3;
        filter: blur(8px);
        z-index: -1;
    }

    .header-text {
        display: flex;
        flex-direction: column;
    }

    .app-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.75rem;
        font-weight: 700;
        background: linear-gradient(135deg, #a78bfa 0%, #818cf8 50%, #6366f1 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 0;
        line-height: 1.2;
        letter-spacing: -0.02em;
    }

    .subtitle {
        color: var(--text-secondary);
        font-size: 0.9rem;
        margin-top: 0.25rem;
        font-weight: 400;
    }

    /* Auth Logo Container */
    .auth-logo-container {
        display: flex;
        justify-content: center;
        margin-bottom: 2rem;
        position: relative;
    }

    .auth-logo {
        border-radius: 24px;
        box-shadow: 
            0 20px 60px rgba(102, 126, 234, 0.3),
            0 0 0 1px rgba(255, 255, 255, 0.1);
        position: relative;
        animation: logoFloat 4s ease-in-out infinite;
    }

    .auth-logo::before {
        content: '';
        position: absolute;
        inset: -2px;
        background: var(--primary-gradient);
        border-radius: 26px;
        opacity: 0.5;
        filter: blur(12px);
        z-index: -1;
    }

    @keyframes logoFloat {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-8px); }
    }

    /* Logout Button */
    .logout-btn {
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        border-radius: 14px;
        font-weight: 600;
        border: none;
        color: white;
        padding: 0.7rem 1.4rem;
        cursor: pointer;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-height: 46px;
        font-size: 14px;
        box-shadow: 0 4px 15px rgba(239, 68, 68, 0.3);
        position: relative;
        overflow: hidden;
    }

    .logout-btn::before {
        content: '';
        position: absolute;
        inset: 0;
        background: linear-gradient(135deg, rgba(255,255,255,0.2) 0%, transparent 50%);
        opacity: 0;
        transition: opacity 0.3s ease;
    }

    .logout-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(239, 68, 68, 0.4);
    }

    .logout-btn:hover::before {
        opacity: 1;
    }

    /* Glass Card */
    .card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 24px;
        padding: 1.75rem;
        box-shadow: 
            0 20px 50px rgba(0, 0, 0, 0.3),
            inset 0 1px 0 rgba(255, 255, 255, 0.05);
        margin-bottom: 1.5rem;
        position: relative;
        overflow: hidden;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    }

    .card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.1), transparent);
    }

    .card:hover {
        border-color: rgba(255, 255, 255, 0.12);
        box-shadow: 
            0 25px 60px rgba(0, 0, 0, 0.4),
            inset 0 1px 0 rgba(255, 255, 255, 0.08);
    }

    .card-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.25rem;
        font-weight: 600;
        margin-bottom: 1.25rem;
        background: linear-gradient(135deg, #c4b5fd 0%, #a78bfa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* Output Box Special Styling */
    .output-box {
        background: rgba(102, 126, 234, 0.05);
        border-color: rgba(102, 126, 234, 0.15);
    }

    .output-box::after {
        content: '';
        position: absolute;
        bottom: 0;
        left: 0;
        right: 0;
        height: 100px;
        background: linear-gradient(to top, rgba(102, 126, 234, 0.05), transparent);
        pointer-events: none;
    }

    /* Modern Buttons */
    .stButton > button {
        background: var(--primary-gradient);
        border-radius: 14px;
        font-weight: 600;
        border: none;
        color: white;
        padding: 0.75rem 1.5rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 100%;
        min-height: 48px;
        font-size: 14px;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        position: relative;
        overflow: hidden;
    }

    .stButton > button::before {
        content: '';
        position: absolute;
        inset: 0;
        background: linear-gradient(135deg, rgba(255,255,255,0.2) 0%, transparent 50%);
        opacity: 0;
        transition: opacity 0.3s ease;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
    }

    .stButton > button:hover::before {
        opacity: 1;
    }

    .stButton > button:active {
        transform: translateY(0);
    }

    /* Form Inputs */
    textarea, input:not([type="checkbox"]):not([type="radio"]) {
        background: rgba(255, 255, 255, 0.03) !important;
        color: var(--text-primary) !important;
        border-radius: 12px !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        transition: all 0.3s ease !important;
        font-family: 'Inter', sans-serif !important;
    }

    textarea:focus, input:focus {
        border-color: rgba(102, 126, 234, 0.5) !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.15) !important;
        background: rgba(255, 255, 255, 0.05) !important;
    }

    .output-box textarea {
        font-size: 15px;
        line-height: 1.7;
        background: rgba(0, 0, 0, 0.2) !important;
    }

    /* Copy Feedback Toast */
    .copy-feedback {
        position: fixed;
        top: 24px;
        right: 24px;
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        padding: 14px 28px;
        border-radius: 14px;
        z-index: 9999;
        animation: slideInBounce 0.5s cubic-bezier(0.68, -0.55, 0.265, 1.55), fadeOut 0.3s ease 1.7s forwards;
        font-weight: 600;
        box-shadow: 0 10px 30px rgba(16, 185, 129, 0.4);
        font-family: 'Inter', sans-serif;
    }

    @keyframes slideInBounce {
        0% { opacity: 0; transform: translateX(100px) scale(0.8); }
        60% { transform: translateX(-10px) scale(1.02); }
        100% { opacity: 1; transform: translateX(0) scale(1); }
    }

    @keyframes fadeOut {
        to { opacity: 0; transform: translateX(50px); }
    }

    /* Navigation Container */
    .nav-container {
        display: flex;
        justify-content: center;
        margin-bottom: 2rem;
        gap: 0.75rem;
    }

    /* Pill Navigation Buttons */
    .nav-pill {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 50px;
        padding: 0.6rem 1.5rem;
        color: var(--text-secondary);
        font-weight: 500;
        transition: all 0.3s ease;
        cursor: pointer;
    }

    .nav-pill:hover, .nav-pill.active {
        background: var(--primary-gradient);
        border-color: transparent;
        color: white;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }

    /* History Actions */
    .history-actions {
        display: flex;
        gap: 0.75rem;
        margin-top: 1rem;
    }

    /* Button Visibility Fix */
    button {
        visibility: visible !important;
        opacity: 1 !important;
    }

    /* Expander Styling */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.05) !important;
        border-radius: 14px !important;
        color: var(--text-primary) !important;
        font-weight: 600 !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        transition: all 0.3s ease !important;
    }

    .streamlit-expanderHeader:hover {
        background: rgba(255, 255, 255, 0.08) !important;
        border-color: rgba(255, 255, 255, 0.12) !important;
    }

    .streamlit-expanderContent {
        background: rgba(0, 0, 0, 0.2) !important;
        border-radius: 0 0 14px 14px !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-top: none !important;
    }

    /* Alert Styling */
    .stAlert {
        background: rgba(255, 255, 255, 0.05) !important;
        border-radius: 14px !important;
        padding: 1rem 1.25rem !important;
        margin: 0.75rem 0 !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        backdrop-filter: blur(10px);
    }

    /* Success Alert */
    .stAlert[data-baseweb="notification"] {
        background: rgba(16, 185, 129, 0.15) !important;
        border-color: rgba(16, 185, 129, 0.3) !important;
    }

    /* Error Alert */
    .element-container .stAlert {
        background: rgba(239, 68, 68, 0.15) !important;
        border-color: rgba(239, 68, 68, 0.3) !important;
    }

    /* Selectbox Styling */
    .stSelectbox > div > div {
        background: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
    }

    .stSelectbox > div > div:hover {
        border-color: rgba(102, 126, 234, 0.3) !important;
    }

    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(255, 255, 255, 0.03);
        border-radius: 16px;
        padding: 6px;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 12px;
        padding: 10px 20px;
        font-weight: 500;
        color: var(--text-secondary);
        transition: all 0.3s ease;
    }

    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(255, 255, 255, 0.05);
        color: var(--text-primary);
    }

    .stTabs [aria-selected="true"] {
        background: var(--primary-gradient) !important;
        color: white !important;
    }

    /* Form Submit Button */
    .stFormSubmitButton > button {
        background: var(--primary-gradient);
        border-radius: 14px;
        font-weight: 600;
        min-height: 48px;
    }

    /* Spinner Animation */
    .stSpinner > div {
        border-color: rgba(102, 126, 234, 0.3) transparent transparent transparent !important;
    }

    /* Info Messages */
    .stInfo {
        background: rgba(79, 172, 254, 0.15) !important;
        border-color: rgba(79, 172, 254, 0.3) !important;
    }

    /* Warning Messages */
    .stWarning {
        background: rgba(245, 158, 11, 0.15) !important;
        border-color: rgba(245, 158, 11, 0.3) !important;
    }

    /* Scrollbar Styling */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }

    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.02);
        border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: rgba(255, 255, 255, 0.2);
    }

    /* Label Styling */
    .stMarkdown label, .stTextInput label, .stTextArea label, .stSelectbox label {
        color: var(--text-secondary) !important;
        font-weight: 500 !important;
        font-size: 0.9rem !important;
    }

    /* Divider */
    hr {
        border-color: rgba(255, 255, 255, 0.1) !important;
    }

    /* Animation for content appearance */
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    .card, .stButton, .stTextInput, .stTextArea, .stSelectbox {
        animation: fadeInUp 0.5s ease-out;
    }

    /* Glow effect for primary actions */
    .glow-effect {
        position: relative;
    }

    .glow-effect::after {
        content: '';
        position: absolute;
        inset: -2px;
        background: var(--primary-gradient);
        border-radius: inherit;
        opacity: 0;
        filter: blur(12px);
        z-index: -1;
        transition: opacity 0.3s ease;
    }

    .glow-effect:hover::after {
        opacity: 0.5;
    }
</style>
""", unsafe_allow_html=True)

# ==================================================
# SESSION STATE
# ==================================================
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "username" not in st.session_state:
    st.session_state.username = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "latest_generated" not in st.session_state:
    st.session_state.latest_generated = {}



if "current_view" not in st.session_state:
    st.session_state.current_view = "generate"  # Can be "generate" or "history"

if "otp_send_message" not in st.session_state:
    st.session_state.otp_send_message = ""

if "otp_verify_message" not in st.session_state:
    st.session_state.otp_verify_message = ""

if "otp_verified" not in st.session_state:
    st.session_state.otp_verified = False

if "reset_identifier" not in st.session_state:
    st.session_state.reset_identifier = ""

if "reset_password_message" not in st.session_state:
    st.session_state.reset_password_message = ""

if "forgot_step" not in st.session_state:
    st.session_state.forgot_step = "send"

if "forgot_identifier" not in st.session_state:
    st.session_state.forgot_identifier = ""

if "regenerate_count" not in st.session_state:
    st.session_state.regenerate_count = 0

if "content_type" not in st.session_state:
    st.session_state.content_type = get_all_content_types()[0] if get_all_content_types() else ""

if "tone" not in st.session_state:
    st.session_state.tone = get_all_tones()[0] if get_all_tones() else ""

if "brand_keywords" not in st.session_state:
    st.session_state.brand_keywords = ""

if "brand_donts" not in st.session_state:
    st.session_state.brand_donts = ""

if "user_input" not in st.session_state:
    st.session_state.user_input = ""

if "clear_all_flag" not in st.session_state:
    st.session_state.clear_all_flag = False

if "login_time" not in st.session_state:
    st.session_state.login_time = None

if "session_expired" not in st.session_state:
    st.session_state.session_expired = False

if "copy_button_enabled" not in st.session_state:
    st.session_state.copy_button_enabled = False

if "is_generating" not in st.session_state:
    st.session_state.is_generating = False

if "copy_triggered" not in st.session_state:
    st.session_state.copy_triggered = False

# ==================================================
# AUTH LOGIC
# ==================================================
def login_user(identifier, password):
    user = get_user_by_email(identifier)
    if not user:
        user = get_user_by_username(identifier)

    if user and bcrypt.checkpw(password.encode(), user["password_hash"].encode()):
        update_user_last_login(user["id"])
        # Store user info in session state
        st.session_state.user_id = user["id"]
        st.session_state.username = user["username"]
        return True
    return False

def register_user(email, password):
    username = email.split("@")[0]
    try:
        return create_user(username, email, password)
    except ValueError as e:
        st.error(str(e))
        return None

def send_forgot_password_otp(identifier):
    # Try to find user by email first, then by username
    user = get_user_by_email(identifier)
    if not user:
        user = get_user_by_username(identifier)

    if not user:
        st.session_state.otp_send_message = "Email or Username not registered"
        return

    otp_result = generate_and_store_otp(user["username"])
    if otp_result and otp_result[0]:  # Check if OTP was generated successfully
        otp = otp_result[0]
        send_otp_email(user["email"], otp, user["username"])
        st.session_state.otp_send_message = "OTP sent to registered email"
    else:
        st.session_state.otp_send_message = "Failed to generate OTP. Please try again."

def verify_otp(identifier, otp):
    # Try to find user by email first, then by username
    user = get_user_by_email(identifier)
    if not user:
        user = get_user_by_username(identifier)

    if not user:
        st.session_state.otp_verify_message = "Email or Username not found"
        return False

    result = verify_otp_db(user["username"], otp)
    if result:
        st.session_state.otp_verify_message = "OTP verified successfully"
        st.session_state.otp_verified = True
        st.session_state.reset_identifier = identifier
    else:
        st.session_state.otp_verify_message = "Invalid OTP"
    return result

def reset_user_password(identifier, new_password):
    # Try to find user by email first, then by username
    user = get_user_by_email(identifier)
    if not user:
        user = get_user_by_username(identifier)

    if not user:
        st.session_state.reset_password_message = "User not found"
        return False

    # Reset password using the username (skip token verification for OTP-based reset)
    result = reset_password(user["username"], new_password=new_password, skip_token_verification=True)
    if result:
        st.session_state.reset_password_message = "Password reset successfully! You can now login with your new password."
        # Clear OTP states
        st.session_state.otp_verified = False
        st.session_state.reset_identifier = ""
        st.session_state.otp_send_message = ""
        st.session_state.otp_verify_message = ""
    else:
        st.session_state.reset_password_message = "Failed to reset password. Please try again."
    return result

def logout_user():
    """Clear session state and log out user"""
    st.session_state.clear()
    st.session_state.authenticated = False
    st.rerun()

# ==================================================
# COPY TO CLIPBOARD FUNCTION
# ==================================================
def get_copy_button_html(text, button_key, button_text="Copy"):
    """Generate HTML for a copy button that copies text to clipboard without Streamlit rerun"""
    # Properly escape the text for HTML attributes and JavaScript
    escaped_text = text.replace('\\', '\\\\').replace("'", "\\'").replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')

    html = f"""
    <button class="copy-btn" onclick="copyToClipboard_{button_key}('{escaped_text}')" style="
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 14px;
        font-weight: 600;
        border: none;
        color: white;
        padding: 0.75rem 1.5rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-height: 48px;
        font-size: 14px;
        width: 100%;
        cursor: pointer;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        font-family: 'Inter', sans-serif;
        position: relative;
        overflow: hidden;
    " onmouseover="this.style.transform='translateY(-2px)'; this.style.boxShadow='0 8px 25px rgba(102, 126, 234, 0.4)';" onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 4px 15px rgba(102, 126, 234, 0.3)';">
        {button_text}
    </button>

    <script>
    if (!window.copyFunctionsRegistered) {{
        window.copyFunctionsRegistered = true;

        function showFeedback(message, isError = false) {{
            const feedback = document.createElement('div');
            feedback.className = 'copy-feedback';
            feedback.textContent = message;
            if (isError) feedback.style.background = 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)';
            document.body.appendChild(feedback);
            setTimeout(() => document.body.removeChild(feedback), 2000);
        }}

        window.copyToClipboard = function(text) {{
            // Try modern Clipboard API first
            if (navigator.clipboard && navigator.clipboard.writeText) {{
                navigator.clipboard.writeText(text).then(() => {{
                    console.log('Text copied to clipboard using modern API');
                    showFeedback('Copied to clipboard!');
                }}).catch(err => {{
                    console.error('Modern API failed, trying fallback: ', err);
                    fallbackCopy(text);
                }});
            }} else {{
                console.log('Modern API not available, using fallback');
                fallbackCopy(text);
            }}
        }}

        function fallbackCopy(textToCopy) {{
            // Create a temporary textarea element
            const textArea = document.createElement('textarea');
            textArea.value = textToCopy;
            textArea.style.position = 'fixed';
            textArea.style.left = '-999999px';
            textArea.style.top = '-999999px';
            document.body.appendChild(textArea);
            textArea.focus();
            textArea.select();

            try {{
                const successful = document.execCommand('copy');
                if (successful) {{
                    console.log('Text copied to clipboard using fallback');
                    showFeedback('Copied to clipboard!');
                }} else {{
                    console.error('Fallback copy failed');
                    showFeedback('Failed to copy. Please try again.', true);
                }}
            }} catch (err) {{
                console.error('Fallback copy error: ', err);
                showFeedback('Failed to copy. Please try again.', true);
            }}

            document.body.removeChild(textArea);
        }}
    }}

    function copyToClipboard_{button_key}(text) {{
        window.copyToClipboard(text);
    }}
    </script>
    """

    return html

# ==================================================
# AUTH UI
# ==================================================
def auth_screen():
    # Display logo at the top with enhanced styling
    logo_html = render_logo("large")
    if logo_html:
        st.markdown(f'''
        <div class="auth-logo-container">
            <div class="auth-logo">{logo_html}</div>
        </div>
        ''', unsafe_allow_html=True)
    
    # Modern title with gradient
    st.markdown('''
    <h1 style="text-align: center; font-family: 'Space Grotesk', sans-serif; font-weight: 700; margin-bottom: 0.5rem;">
        <span style="background: linear-gradient(135deg, #a78bfa 0%, #818cf8 50%, #6366f1 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            GenAI Marketing Generator
        </span>
    </h1>
    <p style="text-align: center; color: #a0aec0; margin-bottom: 2rem; font-size: 1.05rem;">
        Create professional marketing content tailored to your brand in seconds
    </p>
    ''', unsafe_allow_html=True)

    # Show session expired message if applicable
    if st.session_state.session_expired:
        st.markdown('''
        <div style="background: linear-gradient(135deg, rgba(239, 68, 68, 0.2), rgba(220, 38, 38, 0.2)); 
                    border: 1px solid rgba(239, 68, 68, 0.4); border-radius: 14px; 
                    padding: 1rem 1.5rem; margin-bottom: 1.5rem; text-align: center;">
            <div style="font-size: 1.1rem; color: #fca5a5;">
                ⏰ Your session has expired. Please log in again to continue.
            </div>
        </div>
        ''', unsafe_allow_html=True)
        st.session_state.session_expired = False  # Reset the flag

    # Auth card container
    st.markdown('<div class="card" style="max-width: 500px; margin: 0 auto;">', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["Login", "Register", "Forgot Password"])

    # ============ LOGIN TAB ============
    with tab1:
        st.markdown('<div style="padding: 0.5rem 0;">', unsafe_allow_html=True)
        with st.form("login_form", clear_on_submit=False):
            login_identifier = st.text_input("Email or Username", key="login_identifier", placeholder="Enter your email or username")
            login_password = st.text_input("Password", type="password", key="login_password", placeholder="Enter your password")
            login_submitted = st.form_submit_button("Sign In", use_container_width=True)
            
            if login_submitted:
                if not login_identifier or not login_password:
                    st.error("Please fill in all fields")
                elif login_user(login_identifier, login_password):
                    st.session_state.authenticated = True
                    st.session_state.login_time = datetime.now()
                    st.success("Login successful! Redirecting...")
                    st.rerun()
                else:
                    st.error("Invalid credentials. Please check your email/username and password.")
        st.markdown('</div>', unsafe_allow_html=True)

    # ============ REGISTER TAB ============
    with tab2:
        st.markdown('<div style="padding: 0.5rem 0;">', unsafe_allow_html=True)
        with st.form("register_form", clear_on_submit=False):
            reg_email = st.text_input("Email Address", key="register_email", placeholder="Enter your email")
            reg_password = st.text_input("Password", type="password", key="register_password", placeholder="Min. 6 characters")
            reg_submitted = st.form_submit_button("Create Account", use_container_width=True)
            
            if reg_submitted:
                if not reg_email or not reg_password:
                    st.error("Please fill in all fields")
                elif len(reg_password) < 6:
                    st.error("Password must be at least 6 characters long")
                elif "@" not in reg_email:
                    st.error("Please enter a valid email address")
                else:
                    result = register_user(reg_email, reg_password)
                    if result:
                        st.success("Account created successfully! You can now login.")
        st.markdown('</div>', unsafe_allow_html=True)

    # ============ FORGOT PASSWORD TAB ============
    with tab3:
        st.markdown('<div style="padding: 0.5rem 0;">', unsafe_allow_html=True)
        # Step 1: Send OTP
        if st.session_state.forgot_step == "send":
            st.markdown("##### Send OTP")
            st.info("Enter your registered email or username to receive a password reset OTP.")
            
            with st.form("forgot_send_form", clear_on_submit=False):
                forgot_identifier = st.text_input("Email or Username", key="forgot_identifier_input", placeholder="Enter your email or username")
                send_otp_submitted = st.form_submit_button("Send OTP", use_container_width=True)
                
                if send_otp_submitted:
                    if not forgot_identifier:
                        st.error("Please enter your email or username")
                    else:
                        send_forgot_password_otp(forgot_identifier)
                        if st.session_state.otp_send_message:
                            if "sent" in st.session_state.otp_send_message.lower():
                                st.success(f"{st.session_state.otp_send_message}")
                                st.session_state.forgot_step = "verify"
                                st.session_state.forgot_identifier = forgot_identifier
                                st.rerun()
                            else:
                                st.error(f"{st.session_state.otp_send_message}")

        # Step 2: Verify OTP
        elif st.session_state.forgot_step == "verify":
            st.markdown("##### Verify OTP")
            st.info(f"OTP sent to: **{st.session_state.forgot_identifier}**")
            
            with st.form("verify_otp_form", clear_on_submit=False):
                otp_code = st.text_input("Enter OTP", key="forgot_otp", placeholder="Enter 6-digit OTP")
                col1, col2 = st.columns(2)
                with col1:
                    verify_submitted = st.form_submit_button("Verify OTP", use_container_width=True)
                with col2:
                    back_to_send = st.form_submit_button("Back", use_container_width=True)
                
                if back_to_send:
                    st.session_state.forgot_step = "send"
                    st.session_state.otp_send_message = ""
                    st.session_state.otp_verify_message = ""
                    st.rerun()
                
                if verify_submitted:
                    if not otp_code:
                        st.error("Please enter the OTP")
                    elif verify_otp(st.session_state.forgot_identifier, otp_code):
                        st.success(f"{st.session_state.otp_verify_message}")
                        st.session_state.forgot_step = "reset"
                        st.rerun()
                    else:
                        st.error(f"{st.session_state.otp_verify_message}")

        # Step 3: Reset Password
        elif st.session_state.forgot_step == "reset":
            st.markdown("##### Reset Password")
            st.info(f"Resetting password for: **{st.session_state.forgot_identifier}**")
            
            with st.form("reset_password_form", clear_on_submit=False):
                new_pwd = st.text_input("New Password", type="password", key="new_password", placeholder="Min. 6 characters")
                confirm_pwd = st.text_input("Confirm Password", type="password", key="confirm_password", placeholder="Confirm new password")
                col1, col2 = st.columns(2)
                with col1:
                    reset_submitted = st.form_submit_button("Reset Password", use_container_width=True)
                with col2:
                    back_to_verify = st.form_submit_button("Back", use_container_width=True)
                
                if back_to_verify:
                    st.session_state.forgot_step = "verify"
                    st.session_state.reset_password_message = ""
                    st.rerun()
                
                if reset_submitted:
                    if not new_pwd or not confirm_pwd:
                        st.error("Please fill in all fields")
                    elif new_pwd != confirm_pwd:
                        st.error("Passwords do not match")
                    elif len(new_pwd) < 6:
                        st.error("Password must be at least 6 characters long")
                    else:
                        if reset_user_password(st.session_state.forgot_identifier, new_pwd):
                            st.success(f"{st.session_state.reset_password_message}")
                            # Reset all forgot password states
                            st.session_state.forgot_step = "send"
                            st.session_state.forgot_identifier = ""
                            st.session_state.otp_send_message = ""
                            st.session_state.otp_verify_message = ""
                            st.session_state.otp_verified = False
                            st.session_state.reset_identifier = ""
                            st.session_state.reset_password_message = ""
                            st.rerun()
                        else:
                            st.error(f"{st.session_state.reset_password_message}")
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# ==================================================
# GENERATE VIEW
# ==================================================
def auto_generate_content():
    """Callback function to auto-generate content when user fills fields"""
    # Only generate if user has entered some content brief
    if st.session_state.user_input and len(st.session_state.user_input.strip()) > 0:
        with st.spinner("Generating your content..."):
            result = generate_content(
                st.session_state.content_type,
                st.session_state.tone,
                st.session_state.brand_keywords or "",
                st.session_state.brand_donts or "",
                st.session_state.user_input or "",
                0  # Reset regenerate_count for new generation
            )

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            summary = f"{st.session_state.content_type} | {st.session_state.tone}"

            # Save to database with user_id
            try:
                content_id = save_generated_content(
                    content_type=st.session_state.content_type,
                    tone=st.session_state.tone,
                    brand_keywords=st.session_state.brand_keywords or "",
                    brand_donts=st.session_state.brand_donts or "",
                    user_input=st.session_state.user_input or "",
                    generated_content=result,
                    user_id=st.session_state.user_id
                )
                logger.info(f"Content saved to database with ID: {content_id}")
            except Exception as e:
                logger.error(f"Failed to save content to database: {str(e)}")
                content_id = None

            st.session_state.latest_generated = {
                "content": result,
                "timestamp": timestamp,
                "request": summary,
                "content_id": content_id,
                "params": {
                    "content_type": st.session_state.content_type,
                    "tone": st.session_state.tone,
                    "brand_keywords": st.session_state.brand_keywords,
                    "brand_donts": st.session_state.brand_donts,
                    "user_input": st.session_state.user_input
                }
            }

            st.session_state.regenerate_count = 0  # Reset count for new generation
            st.session_state.chat_history.append(("ai", result, timestamp))
            # Enable copy button when content is generated
            st.session_state.copy_button_enabled = True

def render_generate_view():
    """Render the main content generation view with modern layout"""
    # Handle clear all before rendering widgets
    if st.session_state.clear_all_flag:
        st.session_state.content_type = get_all_content_types()[0] if get_all_content_types() else ""
        st.session_state.tone = get_all_tones()[0] if get_all_tones() else ""
        st.session_state.brand_keywords = ""
        st.session_state.brand_donts = ""
        st.session_state.user_input = ""
        st.session_state.latest_generated = {}
        st.session_state.copy_button_enabled = False  # Reset copy button state
        st.session_state.clear_all_flag = False
        st.success("All inputs and generated output cleared!")
        st.rerun()

    # Main content area with responsive columns
    col_left, col_right = st.columns([1, 1.4])

    # ---------------- LEFT: INPUT FORM ----------------
    with col_left:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Content Configuration</div>', unsafe_allow_html=True)

        # Content type and tone in a more compact layout
        content_type = st.selectbox("Content Type", get_all_content_types(), key="content_type")
        tone = st.selectbox("Brand Tone", get_all_tones(), key="tone")
        
        st.markdown('<div style="height: 0.5rem;"></div>', unsafe_allow_html=True)
        
        # Brand guidelines section
        st.markdown('<div style="color: #a0aec0; font-size: 0.85rem; margin-bottom: 0.5rem;">Brand Guidelines</div>', unsafe_allow_html=True)
        brand_keywords = st.text_input("Keywords to Include", value=st.session_state.brand_keywords, key="brand_keywords", placeholder="e.g., innovative, premium, eco-friendly")
        brand_donts = st.text_input("Words to Avoid", value=st.session_state.brand_donts, key="brand_donts", placeholder="e.g., cheap, basic, ordinary")
        
        st.markdown('<div style="height: 0.5rem;"></div>', unsafe_allow_html=True)
        
        # Content brief
        user_input = st.text_area("Content Brief", value=st.session_state.user_input, height=120, key="user_input", placeholder="Describe what you want to create...")
        
        # Check if input fields are filled (content brief is required)
        input_filled = st.session_state.user_input and len(st.session_state.user_input.strip()) > 0
        
        # Generate button - shows only when input is filled, shows loading during generation
        if input_filled:
            if st.session_state.get("is_generating", False):
                # Show loading button during generation
                st.markdown("""
                <div style="margin-top: 1rem;">
                    <button type="button" disabled style="
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        border-radius: 14px;
                        font-weight: 600;
                        border: none;
                        color: white;
                        padding: 0.75rem 1.5rem;
                        width: 100%;
                        min-height: 48px;
                        font-size: 14px;
                        opacity: 0.7;
                        cursor: not-allowed;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        gap: 0.5rem;
                    ">
                        <span style="animation: spin 1s linear infinite; display: inline-block;">⏳</span>
                        Generating...
                    </button>
                </div>
                <style>
                    @keyframes spin {
                        from { transform: rotate(0deg); }
                        to { transform: rotate(360deg); }
                    }
                </style>
                """, unsafe_allow_html=True)
            else:
                # Show generate button when input is filled
                if st.button("Generate Content", use_container_width=True, type="primary", key="generate_content_btn"):
                    st.session_state.is_generating = True
                    with st.spinner("Generating your content..."):
                        auto_generate_content()
                    st.session_state.is_generating = False
                    st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    # ---------------- RIGHT: OUTPUT PANEL ----------------
    with col_right:
        st.markdown('<div class="card output-box">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Generated Content</div>', unsafe_allow_html=True)

        if st.session_state.latest_generated:
            # Output text area with enhanced styling
            st.text_area(
                "Output",
                st.session_state.latest_generated["content"],
                height=320,
                key=f"generated_output_{st.session_state.latest_generated['timestamp']}"
            )

            # Enhanced metadata display
            st.markdown(f"""
            <div style="margin-top: 1rem; padding: 0.75rem 1rem; background: rgba(0,0,0,0.2); border-radius: 10px; border: 1px solid rgba(255,255,255,0.05);">
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem;">
                    <span style="color: #a0aec0; font-size: 0.85rem;">
                        {st.session_state.latest_generated['timestamp']}
                    </span>
                    <span style="color: #c4b5fd; font-size: 0.85rem; background: rgba(102, 126, 234, 0.2); padding: 0.25rem 0.75rem; border-radius: 20px;">
                        {st.session_state.latest_generated['request']}
                    </span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Copy and Regenerate buttons aligned horizontally with equal spacing
            st.markdown('<div style="margin-top: 1rem;">', unsafe_allow_html=True)
            col_copy, col_regen = st.columns([1, 1])
            with col_copy:
                # Copy button using JavaScript for client-side clipboard copy
                copy_html = get_copy_button_html(
                    st.session_state.latest_generated["content"],
                    "output_panel_copy"
                )
                st.markdown(copy_html, unsafe_allow_html=True)
                
                # Track copy action (done via a hidden trigger)
                if st.session_state.get("copy_triggered", False):
                    try:
                        track_copy_action(
                            user_id=st.session_state.user_id,
                            content_id=st.session_state.latest_generated.get("content_id"),
                            content_type=st.session_state.latest_generated["params"].get("content_type")
                        )
                        logger.info(f"Content copied by user {st.session_state.user_id}")
                    except Exception as e:
                        logger.error(f"Failed to track copy action: {str(e)}")
                    st.session_state.copy_triggered = False
            with col_regen:
                if st.button("Regenerate Content", use_container_width=True, key="regenerate_output_panel"):
                    p = st.session_state.latest_generated["params"]
                    st.session_state.regenerate_count += 1
                    with st.spinner("Regenerating your content..."):
                        try:
                            regenerated = generate_content(
                                p["content_type"],
                                p["tone"],
                                p["brand_keywords"],
                                p["brand_donts"],
                                p["user_input"],
                                st.session_state.regenerate_count
                            )

                            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            summary = f"{p['content_type']} | {p['tone']}"

                            # Save regenerated content to database
                            try:
                                content_id = save_generated_content(
                                    content_type=p["content_type"],
                                    tone=p["tone"],
                                    brand_keywords=p["brand_keywords"] or "",
                                    brand_donts=p["brand_donts"] or "",
                                    user_input=p["user_input"] or "",
                                    generated_content=regenerated,
                                    user_id=st.session_state.user_id
                                )
                                logger.info(f"Regenerated content saved to database with ID: {content_id}")
                            except Exception as e:
                                logger.error(f"Failed to save regenerated content to database: {str(e)}")

                            st.session_state.latest_generated["content"] = regenerated
                            st.session_state.latest_generated["timestamp"] = timestamp
                            st.session_state.latest_generated["content_id"] = content_id if 'content_id' in dir() else None
                            st.session_state.chat_history.append(("ai", regenerated, timestamp))
                            # Enable copy button after regenerating
                            st.session_state.copy_button_enabled = True
                            st.rerun()
                        except Exception as e:
                            st.error(f"Failed to regenerate content: {str(e)}. Please try again.")
            st.markdown('</div>', unsafe_allow_html=True)

        else:
            st.markdown('''
            <div style="text-align: center; padding: 3rem 1rem; color: #a0aec0;">
                <div style="font-size: 1.1rem; font-weight: 500; margin-bottom: 0.5rem;">No content generated yet</div>
                <div style="font-size: 0.9rem;">Configure your settings and click "Generate Content" to get started</div>
            </div>
            ''', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

    # ---------------- BOTTOM: ACTION BUTTONS ----------------
    st.markdown('<div style="margin-top: 1.5rem;">', unsafe_allow_html=True)
    
    # Clear All button centered
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        st.markdown('<div style="height: 48px;"></div>', unsafe_allow_html=True)  # Spacer
    
    with col2:
        if st.button("Clear All", use_container_width=True, key="clear_all"):
            st.session_state.clear_all_flag = True
            st.session_state.copy_button_enabled = False  # Reset copy button state
            st.session_state.is_generating = False  # Reset generating state
            st.rerun()
    
    with col3:
        st.markdown('<div style="height: 48px;"></div>', unsafe_allow_html=True)  # Spacer

    st.markdown('</div>', unsafe_allow_html=True)

# ==================================================
# HISTORY VIEW
# ==================================================
def render_history_view():
    """Render the history view with modern styling - loads from database"""
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">Content History</div>', unsafe_allow_html=True)
    st.markdown('<div style="color: #a0aec0; font-size: 0.9rem; margin-bottom: 1rem;">View and manage your previously generated content</div>', unsafe_allow_html=True)
    
    # Load history from database
    db_history = get_content_history(limit=50, user_id=st.session_state.user_id)
    
    # History stats and clear button
    col_stats, col_clear = st.columns([2, 1])
    with col_stats:
        if db_history:
            st.markdown(f'''
            <div style="color: #a0aec0; font-size: 0.9rem;">
                Total entries: <span style="color: #c4b5fd; font-weight: 600;">{len(db_history)}</span>
            </div>
            ''', unsafe_allow_html=True)
    with col_clear:
        if db_history:
            if st.button("Clear All History", use_container_width=True, key="clear_history"):
                deleted_count = delete_all_user_content(st.session_state.user_id)
                st.session_state.chat_history = []
                st.session_state.latest_generated = {}
                st.success(f"Cleared {deleted_count} items from history!")
                st.rerun()
    
    st.markdown('<div style="height: 1rem;"></div>', unsafe_allow_html=True)
    
    if db_history:
        st.markdown('<div style="border-top: 1px solid rgba(255,255,255,0.1); padding-top: 1rem;"></div>', unsafe_allow_html=True)
        
        # Display history items from database
        for i, row in enumerate(db_history):
            content_id = row[0]
            content_type = row[1]
            tone = row[2]
            brand_keywords = row[3] or ""
            brand_donts = row[4] or ""
            user_input = row[5] or ""
            generated_content = row[6]
            edited_content = row[7]
            created_at = row[8]
            
            # Use edited content if available, otherwise use generated content
            display_content = edited_content if edited_content else generated_content
            
            # Create a unique expander for each item
            with st.expander(f"📅 {created_at} | {content_type} | {tone}", expanded=False):
                # Show content info
                st.markdown(f'''
                <div style="margin-bottom: 0.75rem; padding: 0.5rem 0.75rem; background: rgba(255,255,255,0.03); border-radius: 8px; font-size: 0.85rem;">
                    <div style="color: #a0aec0;"><strong>Content Type:</strong> <span style="color: #c4b5fd;">{content_type}</span></div>
                    <div style="color: #a0aec0;"><strong>Tone:</strong> <span style="color: #c4b5fd;">{tone}</span></div>
                    {f'<div style="color: #a0aec0;"><strong>Keywords:</strong> {brand_keywords}</div>' if brand_keywords else ''}
                    {f'<div style="color: #a0aec0;"><strong>Brief:</strong> {user_input[:100]}...</div>' if user_input and len(user_input) > 100 else f'<div style="color: #a0aec0;"><strong>Brief:</strong> {user_input}</div>' if user_input else ''}
                </div>
                ''', unsafe_allow_html=True)
                
                st.text_area("Generated Content", display_content, height=180, key=f"history_display_{content_id}", disabled=True)
                
                # Action buttons - Copy, Use Again, Delete
                st.markdown('<div class="history-actions">', unsafe_allow_html=True)
                col1, col2, col3 = st.columns([1, 1, 1])
                with col1:
                    # Copy button using JavaScript
                    copy_html = get_copy_button_html(display_content, f"history_copy_{content_id}", "Copy")
                    st.markdown(copy_html, unsafe_allow_html=True)
                with col2:
                    # Use again button
                    if st.button("Use Again", key=f"reuse_{content_id}", use_container_width=True):
                        st.session_state.latest_generated = {
                            "content": display_content,
                            "timestamp": str(created_at),
                            "request": f"{content_type} | {tone}",
                            "content_id": content_id,
                            "params": {
                                "content_type": content_type,
                                "tone": tone,
                                "brand_keywords": brand_keywords,
                                "brand_donts": brand_donts,
                                "user_input": user_input
                            }
                        }
                        st.session_state.current_view = "generate"
                        st.rerun()
                with col3:
                    # Delete button
                    if st.button("Delete", key=f"delete_{content_id}", use_container_width=True):
                        if delete_content(content_id, st.session_state.user_id):
                            st.success("Content deleted!")
                            st.rerun()
                        else:
                            st.error("Failed to delete content")
                st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown('''
        <div style="text-align: center; padding: 3rem 1rem; color: #a0aec0;">
            <div style="font-size: 1.1rem; font-weight: 500; margin-bottom: 0.5rem;">No history yet</div>
            <div style="font-size: 0.9rem;">Generate some content to see it appear here</div>
        </div>
        ''', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)



# ==================================================
# SESSION TIMEOUT CHECK
# ==================================================
SESSION_TIMEOUT_MINUTES = 30  # 30 minutes timeout

def get_session_time_remaining():
    """Get the remaining session time in seconds"""
    if st.session_state.login_time:
        elapsed_time = datetime.now() - st.session_state.login_time
        remaining_seconds = (SESSION_TIMEOUT_MINUTES * 60) - elapsed_time.total_seconds()
        return max(0, int(remaining_seconds))
    return 0

def format_time_remaining(seconds):
    """Format remaining seconds into MM:SS format"""
    minutes = seconds // 60
    secs = seconds % 60
    return f"{minutes:02d}:{secs:02d}"

def check_session_timeout():
    """Check if the user session has expired"""
    if st.session_state.login_time:
        elapsed_time = datetime.now() - st.session_state.login_time
        # Session timeout set to 30 minutes
        if elapsed_time.total_seconds() > SESSION_TIMEOUT_MINUTES * 60:
            st.session_state.session_expired = True
            st.session_state.authenticated = False
            st.rerun()

def render_session_timer():
    """Render the session timer in the corner"""
    remaining_seconds = get_session_time_remaining()
    time_str = format_time_remaining(remaining_seconds)
    
    # Determine color based on time remaining
    if remaining_seconds <= 60:  # Less than 1 minute - red warning
        timer_color = "#ef4444"
        bg_color = "rgba(239, 68, 68, 0.15)"
    elif remaining_seconds <= 300:  # Less than 5 minutes - orange warning
        timer_color = "#f59e0b"
        bg_color = "rgba(245, 158, 11, 0.15)"
    else:
        timer_color = "#10b981"
        bg_color = "rgba(16, 185, 129, 0.15)"
    
    st.markdown(f'''
    <div style="position: fixed; top: 10px; right: 10px; z-index: 9999; 
                background: {bg_color}; backdrop-filter: blur(10px);
                border: 1px solid rgba(255,255,255,0.1); border-radius: 12px;
                padding: 8px 16px; font-family: 'Inter', sans-serif;">
        <div style="display: flex; align-items: center; gap: 8px;">
            <span style="font-size: 14px; color: #a0aec0;">Session:</span>
            <span style="font-size: 16px; font-weight: 600; color: {timer_color};">{time_str}</span>
        </div>
    </div>
    ''', unsafe_allow_html=True)

# ==================================================
# MAIN APP
# ==================================================
def main_app():
    # Check for session timeout
    check_session_timeout()
    
    # Render session timer in corner
    render_session_timer()

    # Get logo HTML
    logo_html = render_logo("medium")
    
    # Compact header with logo, title, history button and logout button - all horizontal
    st.markdown(f"""
    <div class="header" style="padding: 0.75rem 1rem; margin-bottom: 1rem;">
        <div class="header-left" style="gap: 1rem; display: flex; align-items: center;">
            {f'<div style="margin-right: 0.5rem;">{logo_html}</div>' if logo_html else ''}
            <div class="header-text">
                <div class="app-title" style="font-size: 1.4rem;">GenAI Marketing Generator</div>
                <div class="subtitle" style="font-size: 0.85rem;">Create professional marketing content tailored to your brand</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Navigation buttons using Streamlit native buttons for proper state management
    col_nav1, col_nav2, col_nav3 = st.columns([3, 1, 1])
    with col_nav2:
        # History button - toggle between generate and history views
        if st.session_state.current_view == "generate":
            if st.button("📜 History", key="nav_history_btn", use_container_width=True):
                st.session_state.current_view = "history"
                st.rerun()
        else:
            if st.button("← Back", key="nav_back_btn", use_container_width=True):
                st.session_state.current_view = "generate"
                st.rerun()
    
    with col_nav3:
        if st.button("Sign Out", key="nav_logout_btn", use_container_width=True):
            logout_user()

    # Render current view
    if st.session_state.current_view == "generate":
        render_generate_view()
    elif st.session_state.current_view == "history":
        render_history_view()

# ==================================================
# ROUTER
# ==================================================
if not st.session_state.authenticated:
    auth_screen()
else:
    main_app()