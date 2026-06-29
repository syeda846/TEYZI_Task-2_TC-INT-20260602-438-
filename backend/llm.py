#PURPOSE: Use Gemini AI to generate intellient text analysis
# This adds human-like reasoning on top of our scoring system:
# - Candidate summaries ("Why this candidate is a good fit")
# - Skill gap analysis ("What they need to learn")
# - Recruiter recommendations ("Who to interview first")

# using groq — completely free, no quota issues
from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
print("Groq AI loaded successfully!")

      #------------------------

#FUNCTION Call Gemini API

def call_gemini(prompt: str) -> str:
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",  # free, fast, powerful
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Groq API error: {e}")
        return f"AI analysis unavailable: {str(e)}"

        #-----------------

#FUNCTION 1: Generate candidate summary

def generate_candidate_summary(candidate: dict, job_description: str, score: float) -> str:
    """
    Generates a human-readable paragraph about why a candidate
    is or isn't a good fit for the role.

    This is what a senior recruiter would write after reviewing
    a resume — we automate it with AI.
    """

    #build a detailed prompt with all candidate info
    prompt = f"""
You are an expert technical recruiter reviewing a candidate for a job position.

JOB DESCRIPTION:
{job_description}

CANDIDATE PROFILE:
Name: {candidate.get('name', 'Unknown')}
Skills: {', '.join(candidate.get('skills',[]))}
Eperience: {'; '. join(candidate.get('experience',[]))}
Education: {'; '.join(candidate.get('education', []))}
Match Score: {score:.1f}%

Write a concise 3-4 sentence professional summary of this candidate.
Cover: their relevant strengths, how well they match the role, and one honest observation.
Be specific — mention actual skills and experience from their profile.
Do NOT use bullet points. Write in paragraph form only.
"""
    
    return call_gemini(prompt)

                   #-----------------------------
#Function 2: Generate skill gap analysis
def generate_skill_gap_analysis(candidate: dict, matched_skills: list, missing_skills: list) -> str:
    """
    Tells the recruiter exactly what skills the candidate has,
    what they're missing, and how hard those gaps are to fill.

    Useful for deciding: "Can we hire and train?" vs "Must find someone else.
    """


    prompt = f"""
You are a technical skills assessor evaluating a candidate's skill gaps.

CANDIDATE NAME: {candidate.get('name', 'Unknown')}

SKILLS THEY HAVE (matched job requirements):
{', '.join(matched_skills) if matched_skills else 'None deteced'}


SKILLS THEY ARE MISSING(required by job):
{', '.join(missing_skills) if missing_skills else 'None - full match'}

Provide a brief skill gap analysis in 3-4 sentences:
1. Acknowledge their strong matched skills
2. Explain the impact of missing skills on job performance
3. Estimate how difficult/long it would take to fill those gaps
Be honest and practical. No bullet points — paragraph form only.
"""

    return call_gemini(prompt)
            #---------------------------

#FUNCTION 3: Generate interview question

def generate_interview_questions(candidate: dict, job_description: str) -> str:
    """
    BONUS FEATURE from the task requirements.
    Generates 5 targeted interview questions based on
    the candidate's profile and the job requirements.

    Questions focus on verifying their claimed skills
    and probing their weak areas.
    """

    prompt = f"""
You are a senior technical interviewer preparing questions for a candidate.

JOB DESCRIPTION:
{job_description}

CANDIDATE PROFILE:
Name: {candidate.get('name', 'Unknown')}
Skills: {', '.join(candidate.get('skills', []))}
Experience: {'; '.join(candidate.get('experience', []))}

Generate exactly 5 interview questions for this candidate.
- 2 questions should verify their claimed technical skills
- 2 questions should explore their practical experience
- 1 question should probe a potential weak area or gap

Format as a numbered list: 1. 2. 3. 4. 5.
Keep each question concise and specific to THIS candidate's profile.
"""
    return call_gemini(prompt)
             #-------------------

#FUNCTION 4: Generate recruiter recommendation

def generate_recommendation(ranked_candidates: list, job_description: str) -> str:
    """
    After all candidates are ranked, this generates an overall
    recommendation for the recruiter — who to interview, who to skip.

    Takes the TOP 3 candidates and gives actionable advice.
    """

    #prepare a summary of top caandidates for the prompt
    candidates_summary = ""
    for c in ranked_candidates[:3]:
        candidates_summary += f"""
-{c['name']} (Rank #{c['rank']}, Score: {c['combined_score']}%)
    Skills: {', '.join(c.get('skills', [])[:5])}
    Matched: {len(c.get('matched_skills', []))} skills
    Missing: {', '.join(c.get('missing_skills', [])[:3])}"""
        
        prompt = f"""
        You are a senior recruiter making final hiring recommendations.

        JOB DESCRIPTION SUMMARY:
        {job_description[:500]}

        TOP CANDIDATES:
        {candidates_summary}

        Write a 4-5 sentence hiring recommendation:
        1. Who should be interviewed first and why
        2. Any concerns about the top candidate
        3. Whether the second candidate is worth interviewing
        4. Overall assessment of the candidate pool quality
        Be direct and actionable. Paragraph form only.
        """

        return call_gemini(prompt)
              #-------------------------------


#Function 5: Full AI analysis for one candidate

def full_candidate_analysis(candidate: dict, job_description: str,
                            score: float, matched_skills: list, missing_skills: list) -> dict:
    """
    Master function — runs ALL AI analyses for one candidate.
    Returns a dictionary with all AI-generated content.

    Called by the dashboard for each candidate after ranking.
    """

    print(f"   Generating AI analysis for {candidate.get('name')}...")

    return {
        "summary": generate_candidate_summary(
            candidate, job_description, score
        ),
        "skill_gap": generate_skill_gap_analysis(
            candidate, matched_skills, missing_skills
        ),
        "interview_questions": generate_interview_questions(
            candidate, job_description
        ),
    }

# ── TEST BLOCK ────────────────────────────────────────────────
if __name__ == "__main__":

    import sys
    sys.path.append(".")
    from backend.parser import extract_text_from_pdf
    from backend.extractor import extract_all
    from backend.matcher import rank_candidates

    print("\n" + "="*55)
    print("  LLM.PY TEST — GEMINI AI ANALYSIS")
    print("="*55)

    # sample job description
    job_description = """
    Junior AI Engineer — Innovation Team
    Requirements:
    - Python, FastAPI, REST APIs
    - Machine learning pipeline development
    - NLP and text processing
    - Scikit-learn or similar ML libraries
    - Git version control
    - Transformers or LLMs experience is a plus
    - Streamlit dashboard experience
    - Data preprocessing and feature engineering
    """

    # load real resume
    print("\n1. Loading resume...")
    raw_text = extract_text_from_pdf(
        "data/sample_resumes/Syeda_Zahra_Saeed_Resume.pdf"
    )
    candidate = extract_all(raw_text)

    # simulate ranking result
    ranked = rank_candidates([candidate], job_description)
    top = ranked[0]

    print(f"\n2. Running AI analysis for: {top['name']}")
    print("-"*55)

    # test each function one by one
    print("\n CANDIDATE SUMMARY:")
    print("-"*40)
    summary = generate_candidate_summary(candidate, job_description, top['combined_score'])
    print(summary)

    print("\n SKILL GAP ANALYSIS:")
    print("-"*40)
    gap = generate_skill_gap_analysis(candidate, top['matched_skills'], top['missing_skills'])
    print(gap)

    print("\n INTERVIEW QUESTIONS:")
    print("-"*40)
    questions = generate_interview_questions(candidate, job_description)
    print(questions)

    print("\n RECRUITER RECOMMENDATION:")
    print("-"*40)
    recommendation = generate_recommendation(ranked, job_description)
    print(recommendation)