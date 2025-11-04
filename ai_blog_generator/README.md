# 📝 AI Blog Generator

An intelligent blog generation tool powered by Google's Gemini AI. Generate multiple technical blog posts automatically with outline-first workflow and customizable length options.

## Features

- 🎯 **Outline-First Workflow**: Generate outlines first, then select sections to expand
- 📏 **Length Control**: Choose short, medium, or long blog posts
- 🔍 **Topic Hints**: Guide AI with focus topics
- 📊 **Progress Tracking**: Real-time progress bars and spinners
- 👀 **Preview**: Preview generated articles before saving
- 💾 **Markdown Export**: Save blogs as Markdown files
- 🎨 **Streamlit UI**: Beautiful, intuitive web interface

## Prerequisites

- Python 3.8+
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

## Installation

1. **Navigate to the directory**
   ```bash
   cd ai_blog_generator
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
   ```

4. **Set up environment variables**
   
   Create a `.env` file in the `ai_blog_generator` directory:
   ```env
   GEMINI_API_KEY=your_gemini_api_key
   GEMINI_MODEL=gemini-2.5-flash  # Optional, defaults to gemini-2.5-flash
   ```

## Usage

### Run the Streamlit app
```bash
streamlit run streamlit_app.py
```

The app will open at `http://localhost:8501`

### Workflow

1. **Input Topics**: Enter titles and descriptions (one per line)
   - Format: `Title - Description` or `Title: Description`
   - Use example buttons for quick testing

2. **Configure Options**:
   - Set topic hints (optional)
   - Choose blog length (short/medium/long)

3. **Generate Outlines**: Click "Generate Outlines"
   - Review AI-generated section outlines
   - Select sections you want to expand

4. **Generate Articles**: Click "Generate Articles for Selected Sections"
   - Preview articles in the app
   - Articles saved to `blog/` directory

### Command-line usage (optional)
```bash
python generate_from_titles.py --input input.json --out blog --hint "Python, Docker"
```

## Project Structure

```
ai_blog_generator/
├── streamlit_app.py    # Main Streamlit web interface
├── generator.py        # Core generation logic (Gemini API)
├── generate_from_titles.py  # CLI script
├── requirements.txt    # Python dependencies
├── blog/              # Generated blog posts (Markdown)
├── templates/         # Blog templates
└── .env               # Environment variables (not in git)
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Google Gemini API key | Required |
| `GEMINI_MODEL` | Model name (e.g., gemini-2.5-flash) | gemini-2.5-flash |

### Blog Length Options

- **Short**: ~600-900 words
- **Medium**: ~900-1200 words (default)
- **Long**: ~1200-1800 words

## API Methods

The app uses two methods to call Gemini API:
1. **Google Generative AI SDK** (primary)
2. **REST API** (fallback)

Automatic fallback ensures compatibility across different Gemini model versions.

## Example Prompts

Try these example topics:
- Python Decorators - Explaining decorators with practical examples
- Docker Networking - Understand bridge, host, and overlay networking
- Async IO in Python - When to use asyncio and patterns to avoid
- FastAPI Auth - JWT auth, dependencies, and best practices
- Kubernetes 101 - Core concepts: Pods, Deployments, Services, Ingress

## Troubleshooting

### API Errors
- Verify `GEMINI_API_KEY` is correct
- Check API quota/limits
- Try different model names if 2.5-flash is unavailable

### Import Errors
```bash
pip install google-generativeai --upgrade
```

### Empty Output
- Check API response in console
- Verify model name is correct
- Try with a simpler prompt first

## License

MIT License - Use freely for personal and commercial projects.

