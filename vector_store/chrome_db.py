#Purpose: Store resume embeddings in ChromaDB for fast semantic search
# This lets recruiters search "find candidates with NLP experience"
# and get instant results based on MEANING, not just keywords

# WHY VECTOR DATABASE?
# Normal database: stores text, searches by exact match
# Vector database: stores numbers (embeddings), searches by meaning
# "Python developer" finds "Python engineer" — they're semantically close

import chromadb
import os
import sys
sys.path.append(".")

from backend.embedder import embed_text, prepare_resume_text

#----SETUP CHROMADB-----------------
#ChromaDB can run in two modes:
#1. In-memory: fast but data lost when program ends
#2. Persistant: saves to disk, data survives restarts

#we use persistent so candidate data is saved between sessions
#Path: vector_store/chroma_db/folder

CHROMA_PATH = "vector_store/chroma_data"

#PersistentClient saves sata to disk automatically
#if folder doesn't exist, ChromaDB creates it
client = chromadb.PersistentClient(path=CHROMA_PATH)


#a "collection" is like a table in a normal database
#we store all resume embeddings in one collection
#get_or_create: if collection exists -> use it, if not -> create it
collection = client.get_or_create_collection(
    name="resumes",
    #metadata tells ChromaDB How to measure similarity
    #cosine = same method we used in embedder.py
    metadata={"hnsw:space": "cosine"}

)

print(f"ChromaDB initialized - collection: 'resumes'")


              #--------------

#FUNCTION 1: Add a single candidate to ChromaDB
def add_candidate(candidate: dict, pdf_filename: str) ->str:
    """
    Stores one candidate's resume embedding in ChromaDB.

    ChromaDB stores 3 things per entry:
    1. id         — unique identifier (we use filename)
    2. embedding  — the vector (384 numbers from sentence-transformers)
    3. metadata   — extra info we want to retrieve later (name, email, skills)
    4. document   — the raw text used to create the embedding

    Returns the candidate ID that was stored.
    """
    #Step 1: prepare resume text for embedding
    #same function we use in matcher.py
    resume_text = prepare_resume_text(candidate)

    #Step 2: convert text to vector
    embedding = embed_text(resume_text)

    #Step 3: create a unique ID for this candidate
    candidate_id = pdf_filename.replace(".pdf", "").replace(" ", "_")

    #Step 4: prepare metadata
    #metadata = extra info stored alongside te embedding
    #ChromaDB can filter by metadata fields
    # IMPORTANT: ChromaDB metadata values must be strings or numbers
    # lists must be converted to strings using join()
    metadata = {
        "name": candidate.get("name", "Unknown"),
        "email": candidate.get("email", ""),
        "phone": candidate.get("phone", ""),
        "skills": ", ".join(candidate.get("skills", [])),
        "filename": pdf_filename,

    }

    #Step 5: add to ChromaDB
    #upsert = insert OR update if ID already exits
    # this prevents duplicates if same resume uploaded twice
    collection.upsert(
        ids=[candidate_id],
        embeddings=[embedding.tolist()],
        metadatas=[metadata],
        documents=[resume_text]
    )

    print(f" Stored in ChromaDB: {candidate.get('name')} (ID: {candidate_id})")
    return candidate_id
        #-----------------------------

#Function 2: Add multiple candidates at once
def add_multiple_candidates(candidates: list, filenames: list) -> list:
    """
    Stores multiple candidates in ChromaDB.
    Called when recruiter uploads several resumes at once.

    candidates and filenames must be same length and same order:
    candidates[0] corresponds to filenames[0], etc.
    
    """

    stored_ids = []

    for candidate, filename in zip(candidates, filenames):
        #zip() pairs each candidate(candidate, filename)
        #like a zipper joining two lists together
        candidate_id = add_candidate(candidate, filename)
        stored_ids.append(candidate_id)

    print(f"\n Total stored in ChromaDB: {len(stored_ids)} candidates")
    return stored_ids

              #-------------------------

#FUNCTION 3: Search for candidates by query
 
def search_candidates(query: str, top_k: int = 5) -> list:
    """
    The CORE feature of ChromaDB - semantic search.

    Recruiter types: "find candidates with NLP and FastAPI experience"
    We convert query to vector, find closest resume vectors.
    Returns top_k most similar candidates.

    This is SEMANTIC — finds related candidates even if
    they use different words than the query.

    top_k = how many results to return (default 5)
    """


    #STEP 1: convert search query to vector
    query_embedding = embed_text(query)


    #STEP 2: check how many candidates are stored
    total = collection.count()
    if total == 0:
        print("No candidates in database yet!")
        return []

    #STEP 3: query ChromaDB
    #n_results = how many similar candidates to return
    # can't request more results than we have candidates
    n_results = min(top_k, total)

    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=n_results,

         # include = what data to return in results
        # metadatas: name, email, skills we stored
        # distances: similarity scores
        # documents: the resume text
        include=["metadatas", "distances", "documents"]
    )


    #STEP 4: Format results into clean list
    #results is a nested dict - we flatten it 
    formatted = []

    for i in range(len(results["ids"][0])):
        # extract distance safely
        # ChromaDB sometimes returns nested tuples — float() ensures clean number
        raw_distance = results["distances"][0][i]

        # if it's a tuple or list, take the first element
        if isinstance(raw_distance, (list, tuple)):
            distance = float(raw_distance[0])
        else:
            distance = float(raw_distance)

        # cosine distance → similarity percentage
        # distance 0 = identical → similarity 100%
        # distance 1 = opposite  → similarity 0%
        similarity = round((1 - distance) * 100, 2)
        
        formatted.append({
            "rank": i + 1,
            "id": results["ids"][0][i],
            "similarity": similarity,
            "name": results["metadatas"][0][i].get("name", "Unknown"),
            "email": results["metadatas"][0][i].get("email", ""),
            "skills": results["metadatas"][0][i].get("skills", ""),
            "filename": results["metadatas"][0][i].get("filename", ""),

        })

        return formatted
    
                       #------------------

#FUNCTION 4: Get total candidate count

def get_candidate_count() -> int:
    """Return how many candidates are stored in ChromaDB"""
    return collection.count()

             #----------------------------
#Function 5: Delete a candidate by ID

def delete_candidate(candidate_id: str) -> bool:
    """
    Removes a candidate from chromaDB by thier ID.
    Used if recruiter wants to remove a resume from the system.
    """

    try:
        collection.delete(ids=[candidate_id])
        print(f"Deleted candidate: {candidate_id}")
        return True
    except Exception as e:
        print(f"Delete failed: {e}")
        return False
    
                 #----------------------

#Funciton 6: clear all candidate

def clear_all_candidates() -> bool:
    """
    Removes ALL candidate from ChromaDB.
    Used to reset system for a new recruitment round.
    """

    try:
        #get all IDs first
        all_data = collection.get()
        all_ids = all_data["ids"]


        if all_ids:
            collection.delete(ids=all_ids)
            print(f"Cleared {len(all_ids)} candidates from ChromaDB")
        else:
            print("Database already empty")

        return True
    except Exception as e:
        print(f"Clear failed: {e}")
        return False
    

    #-----------TEST BLOCK------------
if __name__ == "__main__":
     

    from backend.parser import extract_text_from_pdf
    from backend.extractor import extract_all

    print("\n " + "="*55)
    print("  CHROMADB TEST - VECTOR SEARCH")
    print("="*55)

    #STEP 1: Load real resume
    print("\n1.Loading and extracting resume...")
    raw_text = extract_text_from_pdf(
        "data/sample_resumes/Syeda_Zahra_Saeed_Resume.pdf"
    )

    candidate1 = extract_all(raw_text)


    #Simulate 2 more candidates
    candidate2 = {
         "name": "Ahmed Khan",
        "email": "ahmed@example.com",
        "phone": "0300-1234567",
        "skills": ["python", "sql", "pandas", "data analysis"],
        "experience": ["Data Analyst | XYZ Corp | 2023"],
        "education": ["BS Statistics | Punjab University | 2022"]
    }

    candidate3 = {
        "name": "Sara Ali",
        "email": "sara@example.com",
        "phone": "0321-9876543",
        "skills": ["python", "machine learning", "nlp",
                   "scikit-learn", "fastapi", "git", "docker"],
        "experience": ["ML Engineer | TechCo | 2024"],
        "education": ["BS Computer Science | LUMS | 2023"]
    }

    #STEP 2:Store all in ChromaDB
    print("\n2. Storing candidate in chromaDB..")
    add_multiple_candidates(
        [candidate1, candidate2, candidate3],
        ["Seda_Zahra_saeed_Resume.pdf",
         "Ahmed_Khan.pdf",
         "Sara_Ali.pdf"]
    )

#STEP 3: Check Count----------
    print(f"\n3. Total candidates in database: {get_candidate_count()}")


#Step 4: Search tests
    print("\n4. SEARCH TESTS:") 
    print("="*55)


#test different search queries
    queries = [
      "NLP and machine learning engineer with FastAPI",
      "data analyst with SQL experience",
      "Python developer with deep learning",
    ]

    for query in queries:
        print(f"\n Query: '{query}")
        print("-"*40)

        results = search_candidates(query, top_k=3)

        for r in results:
            print(f"   #{r['rank']}  {r['name']}")
            print(f"    Similarity: {r['similarity']}%")
            print(f"   Skills: {r['skills'][:60]}...")







