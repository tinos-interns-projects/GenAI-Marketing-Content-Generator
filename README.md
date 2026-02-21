# GenAI Marketing Content Generator

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)
![Groq](https://img.shields.io/badge/Groq-API-orange.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

**A premium AI-powered marketing content generator with a modern glassmorphism UI**

[Features](#-features) • [Demo](#-demo) • [Installation](#-installation) • [Usage](#-usage) • [Configuration](#-configuration)

</div>

---

## 📖 Overview

GenAI Marketing Content Generator is a sophisticated SaaS-style application that leverages Groq's Llama 3.1 model to generate professional marketing content tailored to your brand. Built with Streamlit, it features a stunning glassmorphism UI with animated backgrounds, secure user authentication, and comprehensive content management capabilities.

## ✨ Features

### 🤖 AI-Powered Content Generation
- **Groq Llama 3.1 Integration** - Fast, high-quality content generation
- **Smart Language Detection** - Automatically detects and generates content in 10+ languages
- **Retry Logic** - Built-in retry mechanism with exponential backoff for API reliability
- **Content Cleaning** - Automatic removal of markdown artifacts and formatting issues

### 🎨 Multiple Content Types
Generate various types of marketing content:
- Product Descriptions
- Social Media Captions
- Instagram Posts
- Ad Copy (Google, Facebook, etc.)
- Email Marketing Content
- Hashtag Suggestions
- Blog Posts
- Video Scripts
- Press Releases
- Landing Page Copy
- Twitter/X Posts
- LinkedIn Posts
- Product Reviews
- Facebook Posts

### 🎭 Brand Tone Customization
Choose from 25+ brand tones to match your brand voice:
- **Professional** - Formal, authoritative, trustworthy
- **Friendly** - Warm, approachable, conversational
- **Bold** - Confident, energetic, persuasive
- **Luxury** - Elegant, premium, exclusive
- **Casual** - Relaxed, humorous, laid-back
- **Inspirational** - Motivating, uplifting, visionary
- **Educational** - Informative, clear, explanatory
- **Humorous** - Witty, entertaining, clever
- **Minimalist** - Simple, direct, clean
- **Storytelling** - Narrative-driven, emotional
- **Tech-Savvy** - Innovative, cutting-edge
- **Eco-Conscious** - Sustainable, responsible
- And many more...

### 🌐 Multi-Language Support
Supports content generation in:
- English
- Hindi (हिंदी)
- Tamil (தமிழ்)
- Malayalam (മലയാളം)
- Telugu (తెలుగు)
- Kannada (ಕನ್ನಡ)
- Arabic (العربية)
- Spanish (Español)
- French (Français)
- German (Deutsch)

### 🔐 User Authentication & Security
- **Secure Registration/Login** - Password hashing with bcrypt
- **OTP-Based Password Recovery** - Email verification for password resets
- **Session Management** - 30-minute session timeout with automatic logout
- **Input Sanitization** - Protection against prompt injection and SQL injection
- **Brand Profile Management** - Save and reuse brand configurations

### 📜 Content Management
- **Content History** - Track all generated content with timestamps
- **Edit & Regenerate** - Modify and regenerate content as needed
- **One-Click Copy** - Easy clipboard functionality
- **Delete Options** - Remove individual items or clear all history
- **Usage Tracking** - Monitor API calls and token usage

### 🎨 Modern UI/UX
- **Glassmorphism Design** - Modern frosted glass aesthetic
- **Animated Backgrounds** - Floating orbs and gradient animations
- **Responsive Layout** - Works on desktop and tablet devices
- **Dark Theme** - Easy on the eyes with a sophisticated dark palette

---

## 📸 Demo

### Login Screen
The application features a beautiful authentication screen with logo animation and secure login/registration forms.

### Content Generation
Select content type, brand tone, enter your keywords and preferences, and generate professional marketing content in seconds.

### History Management
View, edit, copy, or delete your previously generated content from the History tab.

---

## 🚀 Installation

### Prerequisites

- **Python 3.11+** - [Download Python](https://www.python.org/downloads/)
- **Groq API Key** - [Get one here](https://console.groq.com/)
- **Gmail Account** (optional, for OTP emails) - [App Password Setup](https://myaccount.google.com/apppasswords)

### Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/GenAI-Marketing-Generator.git
   cd GenAI-Marketing-Generator
   ```

2. **Create a virtual environment**
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   
   Copy the example environment file:
   ```bash
   # Windows
   copy .env.example .env
   
   # macOS/Linux
   cp .env.example .env
   ```
   
   Edit `.env` with your credentials:
   ```env
   # Required: Groq API Key
   GROQ_API_KEY=your_groq_api_key_here
   
   # Optional: SMTP Configuration for OTP emails
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   SENDER_EMAIL=your_email@gmail.com
   SENDER_PASSWORD=your_app_password_here
   ```

5. **Run the application**
   ```bash
   streamlit run app.py
   ```

6. **Access the app**
   
   Open your browser and navigate to `http://localhost:8501`

---

## 📋 Usage

### Creating an Account

1. Click on "Register" on the login screen
2. Enter your full name, email, username, and password
3. Click "Create Account"
4. You'll be automatically logged in

### Generating Content

1. **Select Content Type** - Choose from 14+ content types
2. **Choose Brand Tone** - Pick a tone that matches your brand voice
3. **Enter Brand Keywords** - Add keywords to include (comma-separated)
4. **Add Brand Don'ts** (optional) - Specify words/concepts to avoid
5. **Describe Your Content** - Provide details about what you want to generate
6. **Click Generate** - Get your AI-generated marketing content

### Managing Brand Profiles

1. Navigate to "Brand Profiles" in the sidebar
2. Create a new profile with your preferred keywords and tones
3. Save for quick access in future sessions

### Viewing History

1. Click on "History" in the navigation
2. View all your previously generated content
3. Use the copy, edit, or delete buttons to manage entries

---

## ⚙️ Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | Yes | Your Groq API key for content generation |
| `SMTP_SERVER` | No | SMTP server for sending OTP emails |
| `SMTP_PORT` | No | SMTP port (usually 587 for TLS) |
| `SENDER_EMAIL` | No | Email address to send OTP from |
| `SENDER_PASSWORD` | No | App password for email authentication |

### Streamlit Configuration

The app uses a custom Streamlit configuration in [`.streamlit/config.toml`](.streamlit/config.toml):

```toml
[theme]
primaryColor = "#667eea"
backgroundColor = "#0c0c1e"
secondaryBackgroundColor = "#1a1a3e"
textColor = "#ffffff"
```

### Gmail App Password Setup

For Gmail SMTP, you need an App Password:

1. Go to [Google Account Settings](https://myaccount.google.com/)
2. Enable 2-Factor Authentication
3. Navigate to **Security > App passwords**
4. Generate a new app password for "Mail"
5. Use this 16-character password in your `.env` file

---

## 📁 Project Structure

```
GenAI-Marketing-Generator/
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (git-ignored)
├── .env.example                # Environment template
├── .gitignore                  # Git ignore rules
├── README.md                   # This file
├── TODO.md                     # Development roadmap
│
├── backend/                    # Backend logic modules
│   ├── __init__.py             # Module exports
│   ├── generator.py            # AI content generation with Groq
│   ├── brand_tone.py           # Brand tone definitions (25+ tones)
│   ├── content_structure.py    # Content structure analyzer
│   ├── email_service.py        # Email/OTP service
│   ├── rag_engine.py           # Content type definitions
│   └── templates/              # Template guides for content types
│       ├── email.txt
│       ├── captions.txt
│       ├── hashtags.txt
│       └── product_desc.txt
│
├── database/                   # Database layer
│   ├── db.py                   # SQLite database operations
│   └── marketing_content.db    # SQLite database file
│
├── Assets/                     # Static assets
│   └── logo.png                # Application logo
│
└── .streamlit/                 # Streamlit configuration
    ├── config.toml             # Theme and server config
    └── secrets.toml            # Streamlit secrets (git-ignored)
```

---

## 🔧 API Reference

### Content Generation

```python
from backend.generator import generate_content

content = generate_content(
    content_type="Product Description",
    tone="Professional",
    brand_keywords="quality, innovation, reliability",
    brand_donts="cheap, basic",
    user_input="Describe our new smartphone"
)
```

### Brand Tones

```python
from backend.brand_tone import get_all_tones, BRAND_TONES

# Get all available tones
tones = get_all_tones()

# Access specific tone details
professional_tone = BRAND_TONES["Professional"]
```

### Content Types

```python
from backend.rag_engine import get_all_content_types

content_types = get_all_content_types()
# Returns: ['Product Description', 'Social Media Caption', ...]
```

---

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
python -m pytest test_retry_logic.py -v

# Run with coverage
python -m pytest test_retry_logic.py -v --cov=backend
```

---

## 🐛 Troubleshooting

### Common Issues

#### "Failed to generate content" Error
- **Cause**: Invalid or missing Groq API key
- **Solution**: 
  1. Verify your `GROQ_API_KEY` in `.env`
  2. Check API credits at [Groq Console](https://console.groq.com/)
  3. Ensure the key has proper permissions

#### Email/OTP Not Sending
- **Cause**: SMTP configuration issues
- **Solution**:
  1. Verify SMTP credentials in `.env`
  2. For Gmail, ensure you're using an App Password
  3. Check if 2FA is enabled on your email account
  4. Verify SMTP server and port are correct

#### Database Errors
- **Cause**: Missing or corrupted database file
- **Solution**:
  1. The database auto-creates on first run
  2. Check file permissions in the `database/` directory
  3. Delete `marketing_content.db` to reset (caution: loses all data)

#### Clipboard Copy Not Working
- **Cause**: Browser security restrictions
- **Solution**:
  1. Use HTTPS in production (required for Clipboard API)
  2. The app includes a fallback copy method
  3. Try a different browser

#### Rate Limit Errors
- **Cause**: Groq API rate limits exceeded
- **Solution**:
  1. Wait a few seconds between requests
  2. The app has built-in retry logic with exponential backoff
  3. Consider upgrading your Groq API plan

---

## 🗺️ Roadmap

See [TODO.md](TODO.md) for planned features and improvements.

### Upcoming Features
- [ ] Team collaboration features
- [ ] Content scheduling integration
- [ ] More AI model options (OpenAI, Anthropic)
- [ ] Export to various formats (PDF, DOCX)
- [ ] A/B testing for content variations
- [ ] Analytics dashboard

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Code Style
- Follow PEP 8 guidelines
- Add docstrings to new functions
- Update tests for new features
- Update documentation as needed

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [Groq](https://groq.com/) for fast AI inference
- [Streamlit](https://streamlit.io/) for the amazing framework
- [LangChain](https://langchain.com/) for AI orchestration tools

---

## 📞 Support

For issues, feature requests, or questions:

1. **Check Documentation** - Review this README and [TODO.md](TODO.md)
2. **Search Issues** - Check if your issue has been reported
3. **Open an Issue** - Create a new issue with:
   - Clear description of the problem
   - Steps to reproduce
   - Expected vs actual behavior
   - Screenshots if applicable

---

<div align="center">

**Built with ❤️ using Streamlit and Groq**

[⬆ Back to Top](#genai-marketing-content-generator)

</div>
