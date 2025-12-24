# from ingestion.extractors.pdf_extractor import extract_text_from_pdf
# pdf_path = "data/raw/mukundresume.pdf"
# text = extract_text_from_pdf(pdf_path)
# print(text[:2000]) 
from ingestion.extractors.pdf_extractor import extract_text_from_pdf
from ingestion.cleaner import clean_text

pdf_path = "data/raw/mukundresume.pdf"

raw_text = extract_text_from_pdf(pdf_path)
cleaned_text = clean_text(raw_text)

print("------ RAW TEXT ------")
print(raw_text[:800])

print("\n------ CLEANED TEXT ------")
print(cleaned_text[:800])
