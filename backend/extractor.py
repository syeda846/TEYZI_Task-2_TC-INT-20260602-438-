# #backend/extractor.py
# #Purpose: Take raw text from parser.py and extract structured info
# import re   # re = reular expression
#             # lets us find patterns like emails, pone number

# import spacy  #NLP lib - understand human language.

# #loadin english language model we download 
# #its a 'brain' tat reads and understand text

# nlp = spacy.load("en_core_web_sm")

# #--- SKILL LIST ---
# # there are te skills we will searc for in every resume
# SKILLS_LIST = [
#     #languages
#     "python", "javascript", "java", "c++", "r", "sql"
    
#     #ML/AI
#     "machine learning", "deep learning", "nlp",
#     "natural language processing", "computer vision",
#     "scikit-learn", "sklearn", "tensorflow", "pytorch",
#     "keras", "transformers", "bert", "gpt", "llm",
#     "hugging face", "sentence-transformers",

#     # Data
#     "pandas", "numpy", "matplotlib", "seaborn",
#     "data preprocessing", "feature engineering",
#     "model evaluation", "model training",

#     # APIs & Backend
#     "fastapi", "flask", "django", "rest api", "api",

#      # Vector / Databases
#     "chromadb", "faiss", "pinecone", "mongodb",
#     "postgresql", "mysql", "firebase",

#     # Tools
#     "git", "github", "docker", "streamlit",
#     "jupyter", "google colab", "vs code",
#     "openai", "claude", "langchain",


#    # Other
#     "prompt engineering", "ai automation",
#     ]

# #Function : Extract Email
# def extract_email(text:str) -> str:
#     """
#     Uses regex pattern to find email address in text.

#     pattern breakdown:
#     [a-zA-Z0-9._%+-]+     → one or more valid email characters
#     @                   → literal @ symbol
#     [a-zA-Z0-9.-]+      → domain name (gmail, yahoo etc)
#     \.                  → literal dot
#     [a-zA-Z]{2,}        → extension of 2+ letters (.com .pk .org)
#     """

#     pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"

#     #re.searc() scans te whole text and returns FIRST match
#     match = re.search(pattern, text)

#     #.group() returns te actual matched text
#     #if no catch found, return empty string
#     return match.group() if match else ""

#                    #------------------
# #Function 2: Extract phone number

# def extract_phone(text: str) -> str:
#     """
#     Finds phone numbers in various formats:
#     +92 318 4228849
#     0300-1234567
#     (021) 1234567
#     03001234567

#     Pattern breakdown:
#     \+? -> optional + at start
#     \d  -> a digit
#     [\d\s\-(.)]{7,}  -> 7 or more digits/spaces/dashes/brackets
#     \d  -> ends with a digit

#     """

#     #pattern = r"(\+?\d[\d\s-().]{7,}\d)"
#     pattern = r"(\+?\d[\d\-\s().]{7,}\d)"


#     match = re.search(pattern, text)

#     #.strip() removes any extra spaces around number
#     return match.group().strip() if match else ""

#             #------------------
# #Function 3 : Extract Name

# def extract_name(text: str) -> str:
#     """
#     Uses spaCy Named Entity Reconition (NER) to ind a persons name.

#     spaCy reads text and labels things like:
#     PERSON  -> people name
#     ORG     -> organization
#     GPE     -> cities, countries
#     DATE    -> dates

#     We look for the first PERSON entity - thats usually te candidate.

#     """

#     #only scan first 500 characters
#     doc = nlp(text[:500])

#     for ent in doc.ents:
#         if ent.label_ == "PERSON":
#             return ent.text
        
#     #FALLBACK: if spaCy didnot find a name
#     lines = [line.strip() for line in text.split("\n") if line.strip()]
#     return lines[0] if lines else ""

#                     #------------------

# #Function 4: Extract SKILLS

# def extract_skills(text: str) -> list:
#     """
#     Checks if each skill from SKILLS_LIST appears in te resume.
#     Simple but effective keyword matching approach.

#     """

#     #Convert entir text into lowercase first....
#     text_lower = text.lower()

#     found_skills = []

#     for skill in SKILLS_LIST:
#         #checking if skill strin exists anywhere in te text

#         if skill in text_lower:
#             found_skills.append(skill)

#     return found_skills

#                 #-----------------

# #FUNCTION 5 : Extract Education

# def extract_education(text: str)  -> list:
#     """
#     Finds lines that contain education_related keywords.
#     Return those lines as a list.
#     """          

#     education_keywords = [
#          "bachelor", "master", "phd", "b.s", "m.s",
#         "b.sc", "m.sc", "bsc", "msc", "degree",
#         "university", "college", "institute",
#         "computer science", "engineering",
#         "riphah", "aspire", "intermediate",
#     ]


#     found = []
#     lines = text.split("\n")

#     for line in lines:
#         line_clean = line.strip()

#         if not line_clean:
#             continue

#         #any() returns True if AT LEAST one keyword matches

#         if any(kw in line_clean.lower() for kw in education_keywords):
#             found.append(line_clean)

#         seen = set()
#         unique = []
#         for item in found:
#             if item not in seen:
#                  seen.add(item)
#                  unique.append(item)

#         return unique
    
#                         #-------------
# #FUNCTION 6: Extract WORK Experience

# def extract_experience(text: str) -> list:
#     """
#     Finds lines related to work experience.
#     Looks for job titles, company types, employment terms.
#     """

#     experience_keywords = [
#         "intern", "engineer", "developer", "analyst",
#         "manager", "experience", "worked", "employment",
#         "position", "role", "remote", "full-time",
#         "part-time", "contract", "freelance",
#         "teyzik", "codealpha", "advance resources",
#     ]

#     found = []
#     lines = text.split("\n")

#     for line in lines:
#         line_clean = line.strip()

#         if not line_clean:
#             continue

#         #any() returns true if any one of them matches
#         if any(kw in line_clean.lower() for kw in experience_keywords):
#             found.append(line_clean)

#             return found[:10]
        

#            #--------------------
# #MASTER Function: Calling all extractors 

# def extract_all(text: str) -> dict:
#     """
#     Runs all te extractors and return one clean dictionary.
#     Tis is what FastAPI and Streamlit will call later.

#     Returns:
#     {
#     "name": "Syeda Zahra Saeed"
#     "email": "syedsaeeda88@gmail.com"
#     "phone": "+92 318 4228849"
#     "skills": ["python", "fastapi", ...]
#     "education": ["BS Computer Sciences..."]
#     "experience": ["AI Engineerin Intern..."]
#     }
#     """

#     return{
#         "name":  extract_name(text),
#         "email": extract_email(text),
#         "phone": extract_phone(text),
#         "skills": extract_skills(text),
#         "education": extract_education(text),
#         "experience": extract_experience(text),
#     }

#                 #--------------------------
# #TEST BLOCK--------------
# if __name__ == "__main__":

#     #importin parser so we can test on real pdf
#     import sys
#     sys.path.append(".")   #make sure pyton finds our backend folder
#     from backend.parser import extract_text_from_pdf

#     #use resume for testing
#     pdf_path = "data/sample_resumes/Syeda_Zahra_Saeed_Resume.pdf"

#     print("Step 1: Extracting text from PDF...")
#     raw_text = extract_text_from_pdf(pdf_path)

#     print("Step 2: Extractin structured info... \n")
#     result = extract_all(raw_text)

#     for key, value in result.items():
#         print(f"{'='*40}")
#         print(f"   {key.upper()}")
#         print(f"{'='*40}")
#         if  isinstance(value, list):
#             for item in value:
#                 print(f"  .{item}")
#             else:
#                 print(f"    {value}")
#             print()


# backend/extractor.py
import re
import spacy

nlp = spacy.load("en_core_web_sm")

SKILLS_LIST = [
    "python", "javascript", "java", "c++", "r", "sql",
    "machine learning", "deep learning", "nlp",
    "natural language processing", "computer vision",
    "scikit-learn", "sklearn", "tensorflow", "pytorch",
    "keras", "transformers", "bert", "gpt", "llm",
    "hugging face", "sentence-transformers",
    "pandas", "numpy", "matplotlib", "seaborn",
    "data preprocessing", "feature engineering",
    "model evaluation", "model training",
    "fastapi", "flask", "django", "rest api",
    "chromadb", "faiss", "pinecone", "mongodb",
    "postgresql", "mysql", "firebase",
    "git", "github", "docker", "streamlit",
    "jupyter", "google colab", "vs code",
    "openai", "claude", "langchain",
    "prompt engineering", "ai automation",
]


def extract_email(text: str) -> str:
    """
    Looks for 'Email:' label first, then falls back to regex pattern.
    Your resume has:  Email: syedsaeda88@gmail.com
    """

    # METHOD 1: look for "Email:" label directly
    # re.IGNORECASE means it matches "email:", "EMAIL:", "Email:" all the same
    label_match = re.search(r"Email[:\s]+([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})", text, re.IGNORECASE)
    if label_match:
        # group(1) returns what's inside the first () in the pattern
        return label_match.group(1).strip()

    # METHOD 2: fallback — find any email pattern anywhere in text
    pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    match = re.search(pattern, text)
    return match.group().strip() if match else ""


def extract_phone(text: str) -> str:
    """
    Looks for 'Phone:' label first, then falls back to regex.
    Your resume has:  Phone: +92 318 4228849
    """

    # METHOD 1: look for "Phone:" label
    label_match = re.search(r"Phone[:\s]+(\+?[\d\s\-]{7,20})", text, re.IGNORECASE)
    if label_match:
        return label_match.group(1).strip()

    # METHOD 2: fallback — find any phone-like pattern
    pattern = r"\+?[\d]{1,4}[\s\-]?[\d]{3,5}[\s\-]?[\d]{6,8}"
    match = re.search(pattern, text)
    return match.group().strip() if match else ""


def extract_name(text: str) -> str:
    """
    Name is almost always the FIRST line of a resume.
    We grab it directly instead of relying on spaCy.
    Then verify with spaCy as backup.
    """

    # split text into non-empty lines
    lines = [line.strip() for line in text.split("\n") if line.strip()]

    if not lines:
        return ""

    # the very first line is almost always the name
    first_line = lines[0]

    # sanity check: name shouldn't be too long or contain @ or digits
    # if it looks like a name (no special chars, reasonable length)
    if len(first_line) < 60 and "@" not in first_line and not first_line[0].isdigit():
        return first_line

    # FALLBACK: use spaCy NER
    doc = nlp(text[:500])
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return ent.text

    return first_line  # return first line regardless as last resort


def extract_skills(text: str) -> list:
    """
    Keyword matching — checks if each skill appears in resume text.
    """
    text_lower = text.lower()
    found_skills = []

    for skill in SKILLS_LIST:
        if skill in text_lower:
            found_skills.append(skill)

    return found_skills


# def extract_education(text: str) -> list:
#     """
#     Finds education by looking for section header first,
#     then grabbing lines after it.
#     """

#     lines = text.split("\n")
#     found = []
#     in_education_section = False

#     education_keywords = [
#         "bachelor", "master", "phd", "b.s", "m.s",
#         "b.sc", "m.sc", "bsc", "msc", "degree",
#         "university", "college", "institute",
#         "computer science", "engineering",
#         "riphah", "aspire", "intermediate",
#         "2022", "2023", "2024", "2020"
#     ]

#     # section headers that tell us we LEFT the education section
#     stop_keywords = ["experience", "skills", "projects", "certifications", "summary"]

#     for line in lines:
#         line_clean = line.strip()
#         if not line_clean:
#             continue

#         # detect education section header
#         if "education" in line_clean.lower():
#             in_education_section = True
#             continue

#         # stop when we hit another section
#         if in_education_section:
#             if any(kw in line_clean.lower() for kw in stop_keywords):
#                 in_education_section = False
#                 continue
#             found.append(line_clean)

#     # if section detection didn't work, fall back to keyword matching
#     if not found:
#         for line in lines:
#             line_clean = line.strip()
#             if not line_clean:
#                 continue
#             if any(kw in line_clean.lower() for kw in education_keywords):
#                 found.append(line_clean)

#     # remove duplicates
#     seen = set()
#     unique = []
#     for item in found:
#         if item not in seen:
#             seen.add(item)
#             unique.append(item)

#     return unique

def extract_education(text: str) -> list:
    """
    Improved: finds EDUCATION section and grabs only
    institution names, degree names and years — not random lines.
    """

    lines = text.split("\n")
    found = []
    in_education_section = False

    # these signal we've LEFT the education section
    stop_keywords = [
        "work experience", "experience", "skills",
        "projects", "certifications", "professional summary", "summary"
    ]

    # these are what valid education lines look like
    valid_edu_keywords = [
        "university", "college", "institute", "school",
        "bachelor", "master", "phd", "b.sc", "m.sc",
        "bsc", "msc", "degree", "computer science",
        "engineering", "riphah", "aspire", "intermediate",
        "matriculation", "fsc", "fa", "bs", "ms",
        "2018", "2019", "2020", "2021", "2022",
        "2023", "2024", "2025", "2026",
        "present", "graduated"
    ]

    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue

        # detect EDUCATION section header
        # must be a short line that is exactly/mostly "EDUCATION"
        if line_clean.lower() in ["education", "education:", "academic background"]:
            in_education_section = True
            continue

        if in_education_section:
            # stop if we hit another section header
            if any(kw in line_clean.lower() for kw in stop_keywords):
                in_education_section = False
                continue

            # only add line if it contains a valid education keyword
            # this filters out random lines that slipped in
            if any(kw in line_clean.lower() for kw in valid_edu_keywords):
                found.append(line_clean)

    # FALLBACK: if section detection failed entirely
    if not found:
        for line in lines:
            line_clean = line.strip()
            if not line_clean:
                continue
            # only grab short lines with education keywords
            # long lines are descriptions, not education entries
            if (len(line_clean) < 80 and
                any(kw in line_clean.lower() for kw in valid_edu_keywords)):
                found.append(line_clean)

    # remove duplicates
    seen = set()
    unique = []
    for item in found:
        if item not in seen:
            seen.add(item)
            unique.append(item)

    return unique

# def extract_experience(text: str) -> list:
#     """
#     Finds work experience by detecting the WORK EXPERIENCE section header
#     and grabbing lines until the next section starts.
#     """

#     lines = text.split("\n")
#     found = []
#     in_experience_section = False

#     # section headers that tell us we LEFT the experience section
#     stop_keywords = ["education", "skills", "projects", "certifications", "summary"]

#     for line in lines:
#         line_clean = line.strip()
#         if not line_clean:
#             continue

#         # detect work experience section header
#         if "experience" in line_clean.lower() or "work" in line_clean.lower():
#             in_experience_section = True
#             continue

#         # stop when we hit another major section
#         if in_experience_section:
#             if any(kw in line_clean.lower() for kw in stop_keywords):
#                 in_experience_section = False
#                 continue
#             if line_clean:
#                 found.append(line_clean)

#     return found[:15]  # top 15 lines
def extract_experience(text: str) -> list:
    """
    Improved: finds WORK EXPERIENCE section and extracts
    only job title lines and company lines — not summary text.
    """

    lines = text.split("\n")
    found = []
    in_experience_section = False

    # these signal we've LEFT the experience section
    stop_keywords = [
        "education", "technical skills", "skills",
        "projects", "certifications"
    ]

    # job entry lines usually contain these words
    # we use this to identify the START of a job entry
    job_indicators = [
        "intern", "engineer", "developer", "analyst",
        "manager", "designer", "consultant", "executive",
        "lead", "head", "officer", "architect",
        "teyzik", "codealpha", "advance resources",
        "remote", "lahore", "karachi", "islamabad"
    ]

    # date patterns like "June 2026", "2024 – 2025", "Present"
    date_pattern = re.compile(
        r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|"
        r"january|february|march|april|june|july|august|"
        r"september|october|november|december|\d{4}|present)",
        re.IGNORECASE
    )

    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue

        # detect WORK EXPERIENCE section header
        if line_clean.lower() in [
            "work experience", "experience",
            "professional experience", "employment history"
        ]:
            in_experience_section = True
            continue

        if in_experience_section:
            # stop when we hit another section
            if any(kw == line_clean.lower() for kw in stop_keywords):
                in_experience_section = False
                continue

            # ONLY grab lines that are:
            # 1. Job title / company lines (contain job indicators)
            # 2. Date lines (contain month/year)
            # 3. Short lines under 100 chars (not paragraph descriptions)

            # is_job_line = any(kw in line_clean.lower() for kw in job_indicators)
            # is_date_line = bool(date_pattern.search(line_clean)) and len(line_clean) < 40
            # is_short_line = len(line_clean) < 100

            # if is_job_line and is_short_line:
            #     found.append(line_clean)
            # elif is_date_line:
            #     found.append(line_clean)

            is_job_line = any(kw in line_clean.lower() for kw in job_indicators)
            is_date_line = bool(date_pattern.search(line_clean)) and len(line_clean) < 40

            # strict filter: job lines must have | separator (title | company | location)
            # this removes description bullets that accidentally matched keywords
            has_separator = "|" in line_clean

            if is_job_line and has_separator:
                found.append(line_clean)
            elif is_date_line:
                found.append(line_clean)

    return found


def extract_all(text: str) -> dict:
    """
    Master function — runs all extractors, returns clean dictionary.
    """
    return {
        "name":       extract_name(text),
        "email":      extract_email(text),
        "phone":      extract_phone(text),
        "skills":     extract_skills(text),
        "education":  extract_education(text),
        "experience": extract_experience(text),
    }


# ── TEST BLOCK ────────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    sys.path.append(".")
    from backend.parser import extract_text_from_pdf

    pdf_path = "data/sample_resumes/Syeda_Zahra_Saeed_Resume.pdf"

    print("Step 1: Extracting text from PDF...")
    raw_text = extract_text_from_pdf(pdf_path)

    print("Step 2: Extracting structured info...\n")
    result = extract_all(raw_text)

    for key, value in result.items():
        print(f"{'='*40}")
        print(f"  {key.upper()}")
        print(f"{'='*40}")
        if isinstance(value, list):
            for item in value:
                print(f"  • {item}")
        else:
            print(f"  {value}")
        print()

