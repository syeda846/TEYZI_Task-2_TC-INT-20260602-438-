#beckend/parser.py
#Purpose: Open PDF files and extract text from them...
#step 1 of my pipeline - also depends on this 

import fitz     #fitz - import name of PyMuPDF 

#function to extract text from a PDF file
# def extract_text_from_pdf(pdf_path: str) -> str:
#     """
#     Takes a file path to a PDF.
#     Returns all the text inside it as one clean string.
#     """

#     #fitz.open() loads te pdf into memory 
#     doc = fitz.open(pdf_path)

#     #collect text from all pages
#     full_text = ""

# #doc iterate through each page and extract text
#     for page in doc:
#     #get_text() method extracts text from the page
#         text = page.get_text("text")

#     #append the text to our full_text variable
#         full_text += text + "\n"

#         doc.close()

#         return full_text

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Opens a PDF and extracts text from ALL pages.
    Uses 'blocks' mode for better multi-column layout handling.
    """

    doc = fitz.open(pdf_path)
    full_text = ""

    for page_num, page in enumerate(doc):

        # get all text blocks on this page
        # blocks = list of (x0, y0, x1, y1, text, block_no, block_type)
        # sorting by y0 (vertical position) ensures correct reading order
        # top of page → bottom of page
        blocks = page.get_text("blocks")

        # sort blocks by vertical position (y0 = top edge of block)
        # this handles multi-column resumes correctly
        blocks_sorted = sorted(blocks, key=lambda b: (b[1], b[0]))

        page_text = ""
        for block in blocks_sorted:
            # block[4] = the actual text content
            # block[6] = block type (0 = text, 1 = image)
            if block[6] == 0:  # only process text blocks, skip images
                page_text += block[4] + "\n"

        full_text += page_text
        print(f"  Page {page_num + 1}: extracted {len(page_text)} characters")

    doc.close()
    return full_text

#function for extract from Multiple PDF files

def extract_from_multiple_pdfs(pdf_paths: list) -> dict:
    """
    Takes a LIST of PDF file paths.
    returns a dict:
    {"john.pdf": "extracted text..", "sara.pdf": "extracted text..."}

    Used later when recruiter uploads multiple resume at once.
    """

    results = {}

    for path in pdf_paths:
        #path.split("/")[-1] et just file name
        filename = path.split("/")[-1]

        try:
            text = extract_text_from_pdf(path)
            results[filename] = text
            print(f"Extracted: {filename}")
        
        except Exception as e:
            #store error msg
            results[filename] = f"ERROR: {str(e)}"
            print(f"Failed: {filename} -> {e}")
        
        return results
    
    #_______ TEST BLOCK_________

#__name__ = __main__
# ── TEST BLOCK ────────────────────────────────────────────────
# __name__ == "__main__" means:
# "only run this if I execute THIS file directly"
# if another file does: from backend.parser import extract_text_from_pdf
# this block is SKIPPED automatically

if __name__ == "__main__":
     
    import sys
    #sys.argv = list of what you typed in terminal
    if len(sys.argv)> 1:
        path = sys.argv[1]
        extracted = extract_text_from_pdf(path)


        print("\n--- EXTRACTED TEXT (first 1000 chars) ---\n")
        print(extracted[:1000])
        print(f"\n--- TOTAL CHARACTERS EXTRACTED: {len(extracted)} ---")
    

    else:
        print("Usage: python backend/parser.py data/sample_resumes/yourfile.pdf")


