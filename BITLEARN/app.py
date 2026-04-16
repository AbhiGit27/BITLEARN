import streamlit as st
import google.generativeai as genai
from retriever2 import get_relevant_course_context, get_page_image, calculate_hallucination_score
import urllib.request
import urllib.parse
import re

genai.configure(api_key="SET API KEY")
# TWEAK 1: Fixed model name to prevent crashing
model = genai.GenerativeModel('gemini-2.5-flash')

st.set_page_config(layout="wide", page_title="BITlearn")
st.title(" BITlearn")

@st.dialog("Textbook Scan")
def show_page_pop(source, page):
    st.write(f"**{source}** | Page {page}")
    img = get_page_image(source, page)
    if img:
        st.image(img, use_container_width=True)
    else:
        st.error("Failed to render page.")

# Helper for YouTube Feature
def get_yt_videos(query):
    try:
        search_keyword = urllib.parse.quote(f"{query} computer science")
        url = f"https://www.youtube.com/results?search_query={search_keyword}"
        
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
        )
        
        # TWEAK 2: Added timeout=5 so YouTube doesn't hang the app
        html = urllib.request.urlopen(req, timeout=5).read().decode('utf-8')
        
        video_ids = re.findall(r'"videoId":"([a-zA-Z0-9_-]{11})"', html)
        
        unique_ids = []
        for vid in video_ids:
            if vid not in unique_ids:
                unique_ids.append(vid)
                
        if unique_ids:
            return [f"https://www.youtube.com/watch?v={vid}" for vid in unique_ids[:2]]
        else:
            return []
            
    except Exception as e:
        print(f" YouTube Scraper Error: {e}")
        return []

if "data" not in st.session_state: st.session_state.data = None
if "ans" not in st.session_state: st.session_state.ans = None
if "hal_score" not in st.session_state: st.session_state.hal_score = 0
if "yt_links" not in st.session_state: st.session_state.yt_links = []

with st.sidebar:
    st.header(" Settings")
    subject = st.selectbox("Subject", ["All", "OS", "COA", "PPS"])
    
    learning_level = st.selectbox("Learning Level", ["Beginner", "Intermediate", "Advanced"])
    
    language = st.selectbox("Explanation Language", ["English", "Hindi", "Bengali", "Telugu", "Tamil"])
    debug = st.checkbox("Show Debug Info")

q = st.text_input("Ask a question about your syllabus:")
if st.button("Search & Analyze", type="primary"):
    if q:
        with st.spinner("Searching textbooks and calculating metrics..."):
            try:
                # TWEAK 3: AI Query Expander (Handles "fcfs", "algo", etc.)
                expand_prompt = f"Expand any computer science abbreviations or slang in this query (e.g. 'fcfs' -> 'first come first serve'). Return ONLY the expanded text.\nQuery: '{q}'"
                smart_q = model.generate_content(expand_prompt).text.strip()
                if debug: st.sidebar.write(f"Expanded Query: {smart_q}")

                # Pass the EXPANDED query to the retriever
                res = get_relevant_course_context(smart_q, subject=subject, level=learning_level)
                
                if not res:
                    st.error(f"Nothing found for {learning_level} level in {subject}. Try another level.")
                else:
                    st.session_state.data = res
                    ctx = "\n\n".join([f"Source P{r['page']}: {r['text']}" for r in res])
                    
                    level_prompts = {
                        "Beginner": "Use very simple language, basic analogies, and avoid overly complex jargon. Explain it like I am a high school student.",
                        "Intermediate": "Provide a standard college-level explanation with clear definitions.",
                        "Advanced": "Provide a highly technical, deep dive. Focus on architecture, edge cases, and algorithms."
                    }
                    
                    prompt = f"""
                    You are a strict academic AI. Explain '{q}' in {language}.
                    Approach: {level_prompts[learning_level]}
                    
                    CRITICAL: You must construct your explanation ONLY using the facts from the context below. Do not invent outside examples or use external knowledge. 
                    
                    CONTEXT:
                    {ctx}
                    
                    Keep core technical terms in English. Use clean Markdown formatting.
                    """
                    
                    ai_res = model.generate_content(prompt,generation_config=genai.GenerationConfig(temperature=0.1))
                    st.session_state.ans = ai_res.text
                    
                    st.session_state.hal_score = calculate_hallucination_score(ai_res.text, ctx)
                    st.session_state.yt_links = get_yt_videos(smart_q + " " + subject + " " + language)
                    
            except Exception as e:
                st.error(f"An error occurred: {e}")

# --- DISPLAY RESULTS ---
if st.session_state.data and st.session_state.ans:
    c1, c2 = st.columns([1.2, 1]) 
    
    with c1:
        score = st.session_state.hal_score
        color = "#00FF00" if score < 15 else "#FFA500" if score < 40 else "#FF0000"
        
        st.markdown(f"""
        <div style="display: flex; align-items: center; margin-bottom: 10px;">
            <h3 style="margin: 0; padding-right: 10px;"> AI Explanation ({language})</h3>
            <div title="Hallucination Probability: {score}%" 
                 style="width: 15px; height: 15px; border-radius: 50%; background-color: {color}; cursor: help; box-shadow: 0 0 5px {color};">
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(st.session_state.ans)
        
    with c2:
        st.subheader("Top Reference (Main Definition)")
        top_res = st.session_state.data[0]
        st.success(f"Primary Source: {top_res['source']} (Page {top_res['page']})")
        if st.button(f" Open Primary Page {top_res['page']}", key="primary_img"):
            show_page_pop(top_res['source'], top_res['page'])
            
        with st.expander("View Other Found Pages"):
            for i, item in enumerate(st.session_state.data[1:]): 
                st.write(f"**{item['source']}** (Page {item['page']})")
                if st.button(f"Open Page {item['page']}", key=f"b{i}"):
                    show_page_pop(item['source'], item['page'])

        st.subheader("Relevant Tutorials")
        if st.session_state.yt_links:
            for link in st.session_state.yt_links:
                st.video(link)
        else:
            st.caption("No relevant videos found.")