import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# --------------------------------------------------
# Page Configuration
# --------------------------------------------------
st.set_page_config(page_title="SkillBridge AI", layout="centered")

st.markdown("<h1 style='text-align: center;'>🚀 SkillBridge AI</h1>", unsafe_allow_html=True)
st.markdown("<h4 style='text-align: center;'>AI-Powered Career Readiness Intelligence Platform</h4>", unsafe_allow_html=True)

st.info("""
SkillBridge AI analyzes your resume, matches you with industry-relevant job roles, 
and identifies skill gaps to improve your career readiness.
""")

st.write("---")

# --------------------------------------------------
# Cached Dataset Loading (Performance Friendly)
# --------------------------------------------------
@st.cache_data
def load_data():
    return pd.read_csv("job_roles.csv")

df = load_data()
st.caption(f"Dataset contains {len(df)} industry roles.")

# --------------------------------------------------
# Resume Input
# --------------------------------------------------
resume_text = st.text_area(
    "📄 Paste Your Resume Text Below",
    placeholder="Example: Skilled in Python, Machine Learning, SQL, Data Analysis..."
)

# --------------------------------------------------
# Analyze Button
# --------------------------------------------------
if st.button("Analyze Resume"):

    if resume_text.strip() == "":
        st.warning("Please paste your resume text to continue.")
        st.stop()

    # Clean and tokenize resume
    resume_words = re.findall(r'\b\w+\b', resume_text.lower())

    if len(resume_words) < 10:
        st.warning("Resume text is too short for reliable analysis.")
        st.stop()

    # --------------------------------------------------
    # TF-IDF Similarity
    # --------------------------------------------------
    documents = df['skills'].tolist()
    documents.append(resume_text)

    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(documents)

    cosine_scores = cosine_similarity(
        tfidf_matrix[-1], tfidf_matrix[:-1]
    )[0]

    # --------------------------------------------------
    # Hybrid Scoring (Cosine + Skill Overlap)
    # --------------------------------------------------
    final_scores = []

    for i in range(len(df)):
        role_skills = df.iloc[i]['skills'].split()
        matched = list(set(role_skills).intersection(set(resume_words)))
        overlap_ratio = len(matched) / len(role_skills)

        hybrid_score = (0.7 * cosine_scores[i]) + (0.3 * overlap_ratio)
        final_scores.append(hybrid_score)

    final_scores = np.array(final_scores)

    # --------------------------------------------------
    # Threshold Filtering
    # --------------------------------------------------
    threshold = 0.05
    sorted_indices = final_scores.argsort()[::-1]
    valid_indices = [i for i in sorted_indices if final_scores[i] > threshold]

    if len(valid_indices) == 0:
        st.warning("No strong matching role found. Consider improving your skill alignment.")
        st.stop()

    top_indices = valid_indices[:3]

    best_score = final_scores[top_indices[0]] * 100

    # --------------------------------------------------
    # Dynamic Heading
    # --------------------------------------------------
    if best_score < 30:
        st.subheader("⚠ Closest Matching Roles (Low Alignment)")
    else:
        st.subheader("🎯 Top Matching Job Roles")

    # --------------------------------------------------
    # Confidence Level
    # --------------------------------------------------
    confidence_label = (
        "High" if best_score > 60 else
        "Moderate" if best_score > 30 else
        "Low"
    )

    st.write(f"🔍 Confidence Level: **{confidence_label}**")

    # --------------------------------------------------
    # Display Roles + Explainability
    # --------------------------------------------------
    roles = []
    scores_percent = []

    for idx in top_indices:
        role = df.iloc[idx]['role']
        score = final_scores[idx] * 100

        roles.append(role)
        scores_percent.append(score)

        st.write(f"**{role}** — {score:.2f}% match")
        st.caption("Key skills required: " + df.iloc[idx]['skills'])

    # --------------------------------------------------
    # Skill Gap & Readiness Score
    # --------------------------------------------------
    st.write("---")

    best_index = top_indices[0]
    best_role_skills = df.iloc[best_index]['skills'].split()

    matched_skills = list(set(best_role_skills).intersection(set(resume_words)))
    missing_skills = list(set(best_role_skills) - set(resume_words))

    readiness_score = (len(matched_skills) / len(best_role_skills)) * 100
    st.metric("🎯 Career Readiness Score", f"{readiness_score:.2f}%")

    st.subheader("✅ Matched Skills")
    if matched_skills:
        st.write(", ".join(matched_skills))
    else:
        st.write("No strong matching skills found.")

    st.subheader("📉 Missing Skills")
    if missing_skills:
        st.write(", ".join(missing_skills))
    else:
        st.success("Excellent! You match all key skills for this role.")

    # --------------------------------------------------
    # Improvement Suggestions
    # --------------------------------------------------
    st.subheader("📌 Improvement Suggestions")

    if missing_skills:
        for skill in missing_skills:
            st.write(f"👉 Consider learning **{skill}** and building projects around it.")
    else:
        st.success("Your profile is strongly aligned with this role!")

    # --------------------------------------------------
    # Visualization
    # --------------------------------------------------
    st.write("---")
    st.subheader("📊 Role Match Visualization")

    fig, ax = plt.subplots()
    ax.bar(roles, scores_percent)
    ax.set_ylabel("Match Percentage")
    ax.set_title("Top Role Matches")
    plt.xticks(rotation=20)

    st.pyplot(fig)

    # --------------------------------------------------
    # Industry Skill Trends
    # --------------------------------------------------
    st.write("---")
    st.subheader("🔥 Top Industry Skills (Dataset Insights)")

    all_skills = " ".join(df['skills']).split()
    skill_freq = pd.Series(all_skills).value_counts().head(5)

    for skill, count in skill_freq.items():
        st.write(f"**{skill}** — appears in {count} roles")

    # --------------------------------------------------
    # Future Scope
    # --------------------------------------------------
    st.write("---")
    st.subheader("🚀 Future Scope")

    st.write("""
• Bulk resume processing capability  
• Live job market integration  
• Industry demand forecasting  
• Scalable deployment on GPU-accelerated environments  
""")

    st.caption("Designed using vectorized similarity computation suitable for scalable high-performance environments.")