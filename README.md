# 🚀 Multi-Module Automation Suite

A collection of three AI-powered automation tools built with modern web technologies.

## 📦 Projects

### 1. 🔗 LinkedIn Profile Scraper & Summarizer
**Tech Stack**: Python, Streamlit, Selenium, Groq LLM

Scrape LinkedIn profiles and generate AI-powered summaries using Groq's Llama models.

[📖 Documentation](./linkedIn_scrapper/README.md)

### 2. 📝 AI Blog Generator
**Tech Stack**: Python, Streamlit, Google Gemini AI

Generate technical blog posts automatically with outline-first workflow and customizable length options.

[📖 Documentation](./ai_blog_generator/README.md)

### 3. 📞 Autodialer
**Tech Stack**: Ruby on Rails, PostgreSQL, Twilio

Automated phone calling system with AI command interface for natural language call initiation.

[📖 Documentation](./autodialer/README.md)

## 🚀 Quick Start

Each project has its own README with detailed setup instructions. Navigate to the project folder and follow the setup guide.

## 📋 Prerequisites

- **Python 3.8+** (for LinkedIn Scraper and Blog Generator)
- **Ruby 3.4+** (for Autodialer)
- **PostgreSQL 12+** (for Autodialer)
- **Chrome/Chromium** (for LinkedIn Scraper)
- API Keys:
  - Groq API (for LinkedIn Scraper)
  - Google Gemini API (for Blog Generator)
  - Twilio Account (for Autodialer)

## 🔐 Environment Variables

All projects use `.env` files for configuration. See each project's README for required variables.

**⚠️ Important**: `.env` files are gitignored. Never commit API keys or credentials.

## 📁 Project Structure

```
Multi-Module-Automation/
├── linkedIn_scrapper/      # LinkedIn scraping & summarization
├── ai_blog_generator/      # AI-powered blog generation
├── autodialer/            # Automated calling system
└── .gitignore             # Git ignore rules
```

