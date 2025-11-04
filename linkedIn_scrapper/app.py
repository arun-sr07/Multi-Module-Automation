# app.py
import streamlit as st
import pandas as pd
from scrapper import scrape_profiles
from summarizer import summarize_profile

st.set_page_config(page_title="LinkedIn Scraper + Groq Summarizer", layout="wide")

st.title("🧠 LinkedIn Profile Summarizer using Groq LLM")
st.markdown("Paste LinkedIn profile URLs below to scrape and summarize them automatically.")

# Input area for multiple URLs
urls = st.text_area(
    "Enter LinkedIn Profile URLs (one per line):",
    placeholder="https://www.linkedin.com/in/example1/\nhttps://www.linkedin.com/in/example2/"
)

if "results" not in st.session_state:
    st.session_state.results = []  # store scraped + summarized profiles

if st.button("Summarize Profiles"):
    if not urls.strip():
        st.warning("⚠️ Please enter at least one LinkedIn profile URL.")
    else:
        url_list = [u.strip() for u in urls.splitlines() if u.strip()]
        for url in url_list:
            st.markdown(f"### 🔗 Profile: {url}")
            with st.spinner("🕵️‍♂️ Scraping profile..."):
                try:
                    # scrape_profiles expects an iterable of URLs and returns a list
                    results = scrape_profiles([url], login=True, headless=True, save_csv=False)
                    data = results[0] if results else {}
                    name = data.get("name", "N/A")
                    location=data.get("location","N/A")

                    st.success(f"✅ Profile data scraped successfully for {name}!")
                except Exception as e:
                    st.error(f"❌ Failed to scrape {url}: {str(e)}")
                    continue

            with st.spinner("💬 Summarizing using Groq LLM..."):
                try:
                    summary = summarize_profile(data)
                    st.markdown("#### 📝 Summary:")
                    st.write(summary)

                    # Store result
                    st.session_state.results.append({
                        "Profile URL": url,
                        "Name": name,
                        "Location":location,
                        "Summary": summary
                    })
                except Exception as e:
                    st.error(f"❌ Summarization failed: {str(e)}")

# --- CSV Export Section ---
if st.session_state.results:
    st.markdown("## 📤 Export Summaries as CSV")

    df = pd.DataFrame(st.session_state.results)

    # Show table preview
    st.dataframe(df, use_container_width=True)

    # Convert to CSV
    csv_data = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download CSV File",
        data=csv_data,
        file_name="linkedin_summaries.csv",
        mime="text/csv"
    )
