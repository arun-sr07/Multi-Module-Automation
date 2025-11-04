# 🔗 LinkedIn Profile Scraper & Summarizer

A Streamlit web application that scrapes LinkedIn profile data and generates AI-powered summaries using Groq LLM.

## Features

- 🔍 **Profile Scraping**: Extract profile information (name, headline, location, about, experience, education)
- 🤖 **AI Summarization**: Generate professional summaries using Groq's Llama models
- 📊 **CSV Export**: Download scraped and summarized data as CSV
- 🎨 **Modern UI**: Clean Streamlit interface with progress tracking

## Prerequisites

- Python 3.8+
- Chrome/Chromium browser (for Selenium)
- LinkedIn account credentials
- Groq API key ([Get one here](https://console.groq.com/))

## Installation

1. **Clone the repository**
   ```bash
   cd linkedIn_scrapper
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install streamlit groq  # Additional dependencies
   ```

4. **Set up environment variables**
   
   Create a `.env` file in the `linkedIn_scrapper` directory:
   ```env
   LINKEDIN_EMAIL=your_linkedin_email@example.com
   LINKEDIN_PASSWORD=your_linkedin_password
   GROQ_API_KEY=your_groq_api_key
   ```

## Usage

### Run the Streamlit app
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

### Command-line usage (optional)
```bash
python scrapper.py
```

## How It Works

1. **Enter URLs**: Paste LinkedIn profile URLs (one per line)
2. **Scraping**: Selenium automates browser to extract profile data
3. **Summarization**: Groq LLM generates professional summaries
4. **Export**: Download results as CSV

## Project Structure

```
linkedIn_scrapper/
├── app.py              # Streamlit web interface
├── scrapper.py         # Main scraping logic
├── summarizer.py       # Groq LLM integration
├── requirements.txt    # Python dependencies
├── output/            # Generated CSV files
└── .env               # Environment variables (not in git)
```

## Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `LINKEDIN_EMAIL` | Your LinkedIn email | Yes |
| `LINKEDIN_PASSWORD` | Your LinkedIn password | Yes |
| `GROQ_API_KEY` | Groq API key for LLM | Yes |

## Ethical Considerations

⚠️ **Important**: 
- Only scrape public profiles or with explicit permission
- Respect LinkedIn's Terms of Service
- Use LinkedIn's official API for production applications
- Add delays between requests to avoid rate limiting

## Troubleshooting

### ChromeDriver issues
- The app uses `webdriver-manager` to auto-download ChromeDriver
- Ensure Chrome/Chromium is installed and up to date

### Login failures
- Check credentials in `.env`
- LinkedIn may require 2FA verification
- Consider using session cookies for authentication

### API errors
- Verify `GROQ_API_KEY` is correct
- Check Groq API quota/limits

## License

This project is for educational purposes. Use responsibly and in compliance with LinkedIn's Terms of Service.
