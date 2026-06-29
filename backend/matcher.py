#PURPOSE: Compare multiple resume aainst a job description
#and return a ranked list of candidates wit score

#CORe of this system:
#parser.py -> extractor.py -> embedder.py -> matcher.py

import sys
sys.path.append(".")

from backend.embedder import (
    embed_text,
    cosine_similarity,
    prepare_resume_text,
    prepare_jd_text
)

#for percentage calculation
import numpy as np

#FUNCTION 1: Extract required skills from job_description

def extract_jd_skills(jd_text: str) -> list:
    """
    Scans the job description for known skills.
    Same approach as resume skill extraction —
    keyword matching against our skills list.

    This lets us do EXACT skill matching on top of
    semantic similarity for a more accurate score.
    """

    SKILLS_LIST = [
        "python", "javascript", "java", "c++", "r", "sql",
        "machine learning", "deep learning", "nlp",
        "natural language processing", "computer vision",
        "scikit-learn", "tensorflow", "pytorch", "keras",
        "transformers", "bert", "gpt", "llm",
        "hugging face", "sentence-transformers",
        "pandas", "numpy", "matplotlib",
        "data preprocessing", "feature engineering",
        "model evaluation", "model training",
        "fastapi", "flask", "django", "rest api",
        "chromadb", "faiss", "mongodb", "postgresql",
        "git", "github", "docker", "streamlit",
        "jupyter", "openai", "claude", "langchain",
        "prompt engineering", "ai automation",
    ]


    jd_lower = jd_text.lower()
    found = []
    

    for skill in SKILLS_LIST:
        if skill in jd_lower:
            found.append(skill)
    
    return found


                  #--------------------------

#Function 2: Calculate skill match score
def calculate_skill_score(candidate_skills: list, jd_skills: list) -> float:
    """
    Calculates what percentage of required JD skills
    the candidate actually has.

    Example:
        JD requires:   ["python", "fastapi", "nlp", "git", "docker"]
        Candidate has: ["python", "fastapi", "nlp", "git"]
        Score: 4/5 = 0.80 = 80%

    This is EXACT matching — complements semantic similarity.
    
    """

    #if jd as no detectable for easy intersection
    if not jd_skills:
        return 0.0
    
    #convert to sets for easy intersection
    candidate_set = set(candidate_skills)
    jd_set = set(jd_skills)

    #interaction = skills that appear in both
    matched_skills = candidate_set.intersection(jd_set)

    #score = matched/ total required
    score = len(matched_skills)/ len(jd_set)

    return float(score)
            #----------------


#FUNCTION 3: Identify matched and missing skills

def get_skill_gap(candidate_skills: list, jd_skills: list) -> dict:
    """
    Calculates what percentage of required JD skills
    the candidate actually has.

    Example:
        JD requires:   ["python", "fastapi", "nlp", "git", "docker"]
        Candidate has: ["python", "fastapi", "nlp", "git"]
        Score: 4/5 = 0.80 = 80%

    This is EXACT matching — complements semantic similarity.
    """

    candidate_set = set(candidate_skills)
    jd_set = set(jd_skills)

    matched = list(candidate_set.intersection(jd_set))
    missing = list(jd_set.difference(candidate_set))

    return {
        "matched": sorted(matched),
        "missing": sorted(missing)
    }

                 #-------------------------

#FUNCTION 4: Score a single candidate

def score_single_candidate(candidate: dict, job_description: str, jd_skills: list) -> dict:
    """
    Calculates a COMBINED score for one candidate.

    We use TWO scoring methods and combine them:
    1. Semantic Score (60% weight) — meaning-based via embeddings
       Captures: context, related terms, overall fit
    2. Skill Score   (40% weight) — exact keyword matching
       Captures: specific required tools/technologies

    WHY COMBINE? Neither alone is perfect:
    - Semantic only: might miss "must have Docker" requirement
    - Skill only: misses candidates who say "containerization" instead of "Docker"
    - Combined: best of both worlds
    """

    #---SEMANTIC Score----------
    #convert resume to embeddable text

    resume_text = prepare_resume_text(candidate)
    jd_text = prepare_jd_text(job_description)


    #embed both
    resume_vector = embed_text(resume_text)
    jd_vector = embed_text(jd_text)

    #cosine similarity -> semantic score
    semantic_score = cosine_similarity(resume_vector, jd_vector)

    #------SKILL SCORE -------------
    candidate_skills = candidate.get("skills", [])
    skill_score = calculate_skill_score(candidate_skills, jd_skills)

    #-----SKILL GAP--------------
    skill_gap = get_skill_gap(candidate_skills, jd_skills)

    #---- COMBINED SCORE-------------
    #weighted averae: 60% semantic + 40% skill matchin

    SEMANTIC_WEIGHT = 0.60
    SKILL_WEIGHT = 0.40

    combined_score = (
        (semantic_score * SEMANTIC_WEIGHT) +
        (skill_score * SKILL_WEIGHT)
    )



    return {
        "name":           candidate.get("name", "Unknown"),
        "email":          candidate.get("email", ""),
        "phone":          candidate.get("phone", ""),
        "semantic_score": round(semantic_score * 100, 2),
        "skill_score":    round(skill_score * 100, 2),
        "combined_score": round(combined_score * 100, 2),
        "matched_skills": skill_gap.get("matched", []),
        "missing_skills": skill_gap.get("missing", []),
        "skills":         candidate.get("skills", []),
        "experience":     candidate.get("experience", []),
        "education":      candidate.get("education", []),
    }

                     #------------------------

#FUNCTION 5: Rank multiple candidates - MAIN FUNCTION

def rank_candidates(candidates: list, job_description: str) -> list:
    """
    Takes a list of candidate profiles and a job description.
    Returns them RANKED by combined score, highest first.

    This is what the dashboard calls with multiple uploaded resumes.

    Input:
        candidates = [
            {"name": "Zahra", "skills": [...], ...},
            {"name": "Ahmed", "skills": [...], ...},
        ]
        job_description = "We need a Python ML engineer..."

    Output:
        [
            {"name": "Zahra", "combined_score": 78.5, "rank": 1, ...},
            {"name": "Ahmed", "combined_score": 65.2, "rank": 2, ...},
        ]
    """

    print(f"\nRanking {len(candidates)} candidates...")

    # Step 1: extract required skills from JD once
    # we do this ONCE outside the loop — no need to repeat for each candidate
    jd_skills = extract_jd_skills(job_description)
    print(f"Skills detected in JD: {jd_skills}")

    # Step 2: score each candidate
    scored_candidates = []

    for i, candidate in enumerate(candidates):
        print(f"  Scoring candidate {i+1}: {candidate.get('name', 'Unknown')}...")

        result = score_single_candidate(candidate, job_description, jd_skills)
        scored_candidates.append(result)

    # Step 3: sort by combined_score, highest first
    # reverse=True means descending order (100 → 0)
    ranked = sorted(scored_candidates,
                    key=lambda x: x["combined_score"],
                    reverse=True)

    # Step 4: add rank numbers (1st, 2nd, 3rd...)
    for i, candidate in enumerate(ranked):
        candidate["rank"] = i + 1

    return ranked

                 #------------------

#FUNCTION 6: generate a readable summary for each candidate

def generate_summary(ranked_candidate: dict) -> str:
    """
    Creates a human-readable summary for a ranked candidate.
    Used in the dashboard to show a quick overview.
    """

    name = ranked_candidate["name"]
    rank = ranked_candidate["rank"]
    combined = ranked_candidate["combined_score"]
    semantic = ranked_candidate["semantic_score"]
    skill = ranked_candidate["skill_score"]
    matched = ranked_candidate["matched_skills"]
    missing = ranked_candidate["missing_skills"]

    #determine suitability label based on score
    if combined >= 75:
        label = "STRONG FIT"
    elif combined >= 55:
        label = "GOOD FIT"
    elif combined >= 35:
        label = "PARTIAL FIT"
    else: 
        label = "WEAK FIT"

    summary = f"""
{'='*55}
  RANK #{rank} - {name} [{label}]
{'='*55}
  Combined Score : {combined}%
  Semantic Score : {semantic}%
  Skill Score : {skill}%

  Matched Skills : {','.join(matched) if matched else 'None'}
  Missing Skills : {','.join(missing) if missing else 'None'}
{'='*55}
"""
    
    return summary
       #----------------------------------

    #----TEST BLOCK-------------
if __name__ == "__main__":

    from backend.parser import extract_text_from_pdf
    from backend.extractor import extract_all 

    # -----Sample Job Description-----
    job_description = """
    Junior AI Engineer - Innovation Team

    We are looking for a Junior AI Engineer wit strong Python skills and hands_on experience in ML and NLP.

    Requirements:
    - Python, FastAPI, REST APIs
    - Machine learning pipeline development
    - NLP and text processing experience
    - Scikit-learn or similar ML libraries
    - Git version control
    - Experience with transformers or LLMs is a plus
    - Streamlit or similar dashboard tools
    - Data preprocessing and feature engineering
"""
 # ── Load ONE real resume for testing ─────────────────────
    # In production, this will be MULTIPLE uploaded resumes
    # For now we test with your resume duplicated to simulate ranking
    print("loading resume....")
    raw_text = extract_text_from_pdf(
        "data/sample_resumes/Syeda_Zahra_Saeed_Resume.pdf"
    )
    candidate1 = extract_all(raw_text)

    #simulate a second weaker candidate for ranking demo

    candidate2 = {
        "name": "Ahmed Khan (Simulated)",
        "email": "ahmed@example.com",
        "phone": "0300-1234567",
        "skills": ["python", "sql", "pandas"],
        "experience": ["Data Analyst | XYZ Corp | 2023"],
        "education": ["BS Statistics | Punjab University | 2022"]
    }


    candidate3 = {
        "name": "Sara Ali (Simulated)",
        "email": "sara@example.com",
        "phone": "0321-9876543",
        "skills": ["python", "machine learning", "nlp",
                   "scikit-learn", "fastapi", "git", "docker"],
        "experience": ["ML Engineer | TechCo | 2024",
                       "AI Intern | StartupX | 2023"],
        "education": ["BS Computer Science | LUMS | 2023"]
    }


    candidates = [candidate1, candidate2, candidate3]

    #------Rank ALL candidate-------
    ranked = rank_candidates(candidates, job_description)

    #----DIsplay Results-------
    print("\n\n " + "="*55)
    print(" Candidate Ranking Results")
    print("="* 55)

    for candidate in ranked:
        print(generate_summary(candidate))