# summarizer.py
import os
from groq import Groq
from dotenv import load_dotenv
load_dotenv()
def summarize_profile(profile_data):
    """
    Takes scraped LinkedIn profile data (dictionary) and returns a summary using Groq LLM.
    """
    # Ensure API key is set as an environment variable
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    # Construct a meaningful context for summarization
    prompt = f"""
    Summarize the following LinkedIn profile information in a concise and professional way.
    Highlight key skills, achievements, and experience areas that recruiters would value.

    PROFILE DATA:
    {profile_data}
    """

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",  # You can also use "llama3-70b-8192" if preferred
        messages=[
            {"role": "system", "content": "You are a professional recruiter assistant that summarizes LinkedIn profiles."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.6,
    )

    summary = response.choices[0].message.content.strip()
    return summary
