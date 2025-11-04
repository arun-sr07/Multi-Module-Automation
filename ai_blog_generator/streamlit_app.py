import streamlit as st
import json
from generator import generate_from_list, generate_outline, generate_article, save_markdown
from dotenv import load_dotenv
load_dotenv()

st.set_page_config(page_title="AI Blog Generator", layout="wide")


st.title("🧠 AI Blog Generator (Gemini API)")
st.markdown("Generate multiple technical blogs automatically with Gemini API.")


st.subheader("Input topics")
st.caption("Tip: One topic per line. Use 'Title - Description' or 'Title: Description'.")
user_input = st.text_area(
    "Titles and descriptions",
    height=160,
    placeholder="Python Decorators - Explaining decorators in Python.\nDocker Basics: Containerization for beginners\nAPI Design in FastAPI - Best practices and examples",
)

col_a, col_b = st.columns(2)
with col_a:
    topic_hint = st.text_input("Topic hint (optional)", value="Python, API design, Docker basics")
with col_b:
    length = st.selectbox("Blog length", ["short", "medium", "long"], index=1)

st.markdown("Examples:")
ex1, ex2, ex3, ex4, ex5 = st.columns(5)
examples = [
    ("Python Decorators", "Explaining decorators in Python with practical examples"),
    ("Docker Networking", "Understand bridge, host, and overlay networking"),
    ("Async IO in Python", "When to use asyncio and patterns to avoid"),
    ("FastAPI Auth", "JWT auth, dependencies, and best practices"),
    ("Kubernetes 101", "Core concepts: Pods, Deployments, Services, Ingress"),
]
for i, (title, desc) in enumerate(examples):
    btn_col = [ex1, ex2, ex3, ex4, ex5][i]
    if btn_col.button(title):
        seed_line = f"{title} - {desc}"
        user_input = (user_input + ("\n" if user_input else "") + seed_line)
        st.experimental_rerun()


# Session storage
if "outlines" not in st.session_state:
    st.session_state.outlines = []  # [{title, description, sections: [..]}]
if "selections" not in st.session_state:
    st.session_state.selections = {}  # title -> set(indexes)


def parse_lines_to_items(text: str):
    items = []
    for raw in (text or "").splitlines():
        line = raw.strip()
        if not line:
            continue
        if ":" in line:
            t, d = line.split(":", 1)
        elif " - " in line:
            t, d = line.split(" - ", 1)
        else:
            t, d = line, ""
        items.append({"title": t.strip(), "description": d.strip()})
    return items


st.subheader("Step 1: Generate outlines")
if st.button("Generate Outlines"):
    items = parse_lines_to_items(user_input)
    if not items:
        st.warning("Please enter at least one topic.")
    else:
        st.session_state.outlines = []
        st.session_state.selections = {}
        progress = st.progress(0)
        with st.spinner("Generating outlines..."):
            total = len(items)
            for i, it in enumerate(items, start=1):
                try:
                    sections = generate_outline(it["title"], it.get("description", ""), topic_hint=topic_hint, length=length)
                except Exception as e:
                    sections = [f"Error generating outline: {e}"]
                st.session_state.outlines.append({
                    "title": it["title"],
                    "description": it.get("description", ""),
                    "sections": sections,
                })
                progress.progress(int(i * 100 / total))


if st.session_state.outlines:
    st.subheader("Step 2: Select sections to generate")
    for idx, item in enumerate(st.session_state.outlines):
        st.markdown(f"### {item['title']}")
        selected_indexes = set()
        for si, section in enumerate(item["sections"]):
            key = f"sec_{idx}_{si}"
            checked = st.checkbox(section, key=key)
            if checked:
                selected_indexes.add(si)
        st.session_state.selections[item["title"]] = selected_indexes

    if st.button("Generate Articles for Selected Sections"):
        files_created = []
        previews = []  # (title, path, article)
        total_topics = len(st.session_state.outlines)
        progress = st.progress(0)
        with st.spinner("Generating full articles..."):
            for i, item in enumerate(st.session_state.outlines, start=1):
                indexes = list(st.session_state.selections.get(item["title"], []))
                selected_sections = [item["sections"][j] for j in indexes] if indexes else item["sections"]
                try:
                    article = generate_article(
                        item["title"],
                        item.get("description", ""),
                        selected_sections,
                        topic_hint=topic_hint,
                        length=length,
                    )
                except Exception as e:
                    article = f"Error generating article: {e}"
                path = save_markdown(item["title"], article, out_dir="blog")
                files_created.append(path)
                previews.append((item["title"], path, article))
                progress.progress(int(i * 100 / total_topics))
        st.success(f"Generated {len(files_created)} articles.")
        for f in files_created:
            st.markdown(f"- ✅ {f}")

        st.subheader("Preview Articles")
        for title, path, article in previews:
            with st.expander(f"Preview: {title}"):
                st.markdown(article)