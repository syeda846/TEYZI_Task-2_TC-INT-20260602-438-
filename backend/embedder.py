#Purpose: Convert text into numerical vectors(embeddins)
# These vectors let us mathematically compare resumes vs job descriptions
# Similar text = vectors that are close together in space

from sentence_transformers import SentenceTransformer
import numpy as np

#--------Load Model-----------
#SentenceTransformer converts sentence into 384-dimensional vectors
#'all-MiniLM-L6-v2' is best balance of:
# - Speed(small model, runs on CPU)
# - Accuracy(understand context and meaning)
# - Size(only 80MB download)
# This downloads automatically on first run — may take 1-2 minutes
# After that it's cached locally — instant load every time

print("Loading embeddin model...")
model = SentenceTransformer('all-MiniLM-L6-v2')
print("Model Loaded Successfully!")


           #----------------
#Function 1: Embed a single text
def embed_text(text: str) -> np.array:
    """
    Convert a single strin of text into a vector.

    Example:
        "Python developer wit NLP experience"
        -> [0.23, -0.14, 0.87, ...] (384 numbers)

    These numbers capture the meaning of text, not just words themselves.

    """

    #encode() is main method - convert text to vectors
    #convert_to_numpy=True returns a numpy array 
    embedding = model.encode(text, convert_to_numpy=True)

    return embedding

       #-----------------------------
#Function 2: Embed multiple text at once

def embed_multiple(text: list) -> np.ndarray:
    """
    Convert a LIST of texts into vectors all at once.
    Much faster tan callin embed_text() in a loop.
    because the model processes them in batches.

    Example:
       ["resume 1 text", "resume 2 text", "resume 3 text"]
       -> array of shapes(3, 384)
          3 resumes * 384 numbers each
    """

     # show_progress_bar=True displays a progress bar in terminal
    # useful when processing 50+ resumes

    embeddings = model.encode(text,
                              convert_to_numpy=True,
                              show_progress_bar=True)
    
    return embeddings 


                 #--------------------

#Function 3: Calculate similarity between two vectors

def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    """
    Measures how similar two vectors are.
    Returns a score between 0.0 and 1.0:
       1.0 = identical meaning
       0.8 = very similar
       0.5 = somewhat related
       0.0 = completely unrelated

    Why COSINE? It measures te ANGLE between vectors, not the distance. This means length doesn't matter - a short resume and long resume can still match perfectly if they talk about te same skills.


    Match:
         cosine_similarity = (A . B) / (|A| * |B|)
         where . is dot product and |x| is magnitude
    """

#np.dot() = dot product of two vectors
#multiplies each pair of numbers and sums them up
    dot_product = np.dot(vec1, vec2)


    #np.linalg .norm() = magnitude(length) of vector
    # this  normalies so length doesn't affect the score
    magnitude = np.linalg.norm(vec1) * np.linalg.norm(vec2)

    #avoid division by ero if either vector is empty
    if magnitude == 0:
        return 0.0
    
    #clip() ensures result stays between -1 and 1
    #then we convert to Python float for clean output

    similarity = float(np.clip(dot_product/ magnitude, -1.0, 1.0))

    return similarity


             #------------------------

#FUNCTION 4: Prepare resume text for embedding

def prepare_resume_text(candidate: dict) -> str:
    """
    Takes the extracted candidate dictionary from extractor.py and converts it into one clean string for embedding.

    WHY? The model works best on clean, focused text.
    We combine the most important fields: skills, experience, education.
    We weight skills more by repeating them - tis makes skills matching more accurate.

    Input: {"name": "Zahra", "skills": ["python", "nlp",..]}
    Output: "Skills: python nlp python nlp
            Experience: AI Engineer...
            Education: BS Computer Science..."
    """

    parts = []

    #SKILLS - most important for job matching
    # we add skills TWICE to give them more weight in the vector
    if candidate.get("skills"):
        skills_text = " ".join(candidate["skills"])
        parts.append(f"Skills: {skills_text}")
        parts.append(f"Technical experties: {skills_text}")

    #Experience - jon titles and companies
    if candidate.get("experience"):
        experience_text = " ".join(candidate["experience"])
        parts.append(f"Experience: {experience_text}")

    #Education - degrees and institution
    if candidate.get("education"):
        education_text = " ".join(candidate["education"])
        parts.append(f"Education: {education_text}")

    #join all parts wit newline
    return "\n".join(parts)

              #------------------
        
#FUNCTION 5: Prepare job description text for embedding

def prepare_jd_text(job_description: str) -> str:
    """
    Cleans and prepare job description text for embedding.
    Removes extra whitespace and normalizes the text.
    """

    #strip() removes leading/trailing witespace
    #split() + job() collapses multiple spaces into one

    cleaned = " ".join(job_description.strip().split())

    return cleaned

          #-----------------------
#FUNCTION 6: Score a candidate aainst a job description
def score_candidate(candidate: dict, job_description: str) -> float:
    """
    Master function — takes a candidate profile and job description,
    returns a match score between 0.0 and 1.0.

    This is the core of our matching engine.

    Steps:
    1. Prepare candidate text from their profile
    2. Embed candidate text → vector
    3. Embed job description → vector
    4. Calculate cosine similarity between both vectors
    5. Return score
    """

    #Step 1: prepare texts
    resume_text = prepare_resume_text(candidate)
    jd_text = prepare_jd_text(job_description)

    #step 2 & 3: Convert bot to vectors
    resume_vector = embed_text(resume_text)
    jd_vector = embed_text(jd_text)


    #Step 4: Calculate similarity
    score = cosine_similarity(resume_vector, jd_vector)

    return score
                   #-------------------------------

#--------TEST BLOCK-----------
if __name__ == "__main__":

    import sys
    sys.path.append(".")
    from backend.parser import extract_text_from_pdf
    from backend.extractor import extract_all


    print("\n" + "="*50)
    print("  EMBEDDER TEST")
    print("="*50)

  #Step 1: extract candidate info from real resume
    print("\n1. Loading resume...")
    raw_text = extract_text_from_pdf(
        "data/sample_resumes/Syeda_Zahra_Saeed_Resume.pdf"
    )

    candidate = extract_all(raw_text)
    print(f"Candidate: {candidate['name']}")

    #Step 2 : define a sample jon decription 
    job_description = """
    We are looking for a Junior AI Engineer with experience in Python,
    machine learning, and NLP. The candidate should have hands-on
    experience building ML pipelines, REST APIs, and deploying models.
    Knowledge of FastAPI, Scikit-learn, and Git is required.
    Experience with transformers and NLP is a strong plus.
    """


    #Step 3: score candidate
    print("\n. Scorin a candidate aainst job description...")
    score = score_candidate(candidate, job_description)

    #Step 4: show results
    print(f"\n{'='*50}")
    print(f"  MATCH SCORE: {score:.2%}")
    print(f"{'='*50}")

    #step 5: show what text was embedded
    print("\n3. Resume text sent to model:")
    print("-"*40)
    print(prepare_resume_text(candidate))

    #Step 6: test similarity wit different text
    print("\n4. Quick similarity tests:")
    print("-"*40)

    texts = [
        ("Python ML engineer", "Python machine learning developer"),
        ("Python ML engineer", "Java backend developer"),
        ("NLP transformer models", "natural language processing BERT"),
        ("cooking recipes", "machine learning engineer"),
    ]
    for text1, text2 in texts:
        vec1 = embed_text(text1)
        vec2 = embed_text(text2)
        sim = cosine_similarity(vec1, vec2)
        print(f"   '{text1}'")
        print(f"   '{text2}'")
        print(f" -> Similarity: {sim:.2%}\n")


