"""
One-time PDF ingestion script.
Downloads COG LTFU guidelines and loads them into ChromaDB for RAG.
Run: python ingest.py
"""
import os
import urllib.request
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

GUIDELINES_DIR = Path(__file__).parent / "data" / "guidelines"
CHROMA_DIR = Path(__file__).parent / "data" / "chroma"

PDFS = {
    "COG_LTFU_Comprehensive_v6.pdf": "https://survivorshipguidelines.org/pdf/2025/COG_LTFU_Guidelines_Comprehensive_v6.pdf",
    "COG_LTFU_Guidelines_Only_v6.pdf": "https://survivorshipguidelines.org/pdf/2025/COG_LTFU_Guidelines_Only_v6.pdf",
}


def download_pdfs():
    GUIDELINES_DIR.mkdir(parents=True, exist_ok=True)
    for filename, url in PDFS.items():
        dest = GUIDELINES_DIR / filename
        if dest.exists():
            print(f"  Already exists: {filename}")
            continue
        print(f"  Downloading {filename}...")
        urllib.request.urlretrieve(url, dest)
        print(f"  Saved to {dest}")


def ingest():
    import pdfplumber
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_community.vectorstores import Chroma
    from langchain_community.embeddings import HuggingFaceEmbeddings

    print("Downloading COG LTFU guidelines...")
    download_pdfs()

    print("Extracting text from PDFs...")
    all_text = []
    for pdf_path in GUIDELINES_DIR.glob("*.pdf"):
        print(f"  Processing {pdf_path.name}...")
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text and len(text.strip()) > 50:
                    all_text.append({
                        "content": text.strip(),
                        "source": pdf_path.name,
                        "page": i + 1,
                    })
        print(f"  Extracted {len(all_text)} pages so far.")

    if not all_text:
        print("No text extracted. PDFs may be image-based. Using fallback guideline summaries.")
        all_text = get_fallback_guidelines()

    print(f"Total pages/chunks before splitting: {len(all_text)}")

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    docs = []
    metadatas = []
    for item in all_text:
        chunks = splitter.split_text(item["content"])
        for chunk in chunks:
            docs.append(chunk)
            metadatas.append({"source": item["source"], "page": item["page"]})

    print(f"Total chunks to embed: {len(docs)}")

    print("Building vector store (this may take a minute)...")
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vectorstore = Chroma.from_texts(
        texts=docs,
        embedding=embeddings,
        metadatas=metadatas,
        persist_directory=str(CHROMA_DIR),
        collection_name="cog_ltfu_guidelines",
    )
    vectorstore.persist()
    print(f"Vector store built with {len(docs)} chunks. Saved to {CHROMA_DIR}")


def get_fallback_guidelines():
    """
    Structured fallback if PDFs can't be parsed.
    Based on published COG LTFU v6.0 guideline summaries.
    """
    guidelines = [
        {
            "content": """CARDIAC SURVEILLANCE — Anthracyclines (Doxorubicin, Daunorubicin, Epirubicin, Idarubicin)
Late Effect: Cardiomyopathy, congestive heart failure, arrhythmias.
Risk Factors: Higher cumulative dose (≥250 mg/m² doxorubicin equivalent), younger age at treatment, mediastinal radiation, female sex.
Recommended Surveillance:
- Echocardiogram (or MUGA scan): Every 1-2 years for high-risk (cumulative dose ≥300 mg/m² or any dose + mediastinal RT). Every 2 years for moderate risk (100-299 mg/m²). Every 5 years for lower risk (<100 mg/m²).
- Blood pressure and lipid panel: Annually.
- EKG: As clinically indicated.
Guideline: COG LTFU v6.0, Cardiac Section, Table C1.""",
            "source": "fallback_guidelines",
            "page": 1,
        },
        {
            "content": """CARDIAC SURVEILLANCE — Mediastinal/Chest Radiation
Late Effect: Coronary artery disease, valvular disease, pericarditis, carotid artery stenosis.
Risk Factors: Radiation dose ≥30 Gy to mediastinum/heart, anthracycline co-exposure, cardiovascular risk factors.
Recommended Surveillance:
- Echocardiogram: Every 2 years if radiation ≥30 Gy; every 5 years if 15-29 Gy.
- Fasting lipid panel: Annually starting 2 years post-treatment.
- Blood pressure: Annually.
- Carotid ultrasound: Every 5 years for survivors with neck/mediastinal radiation ≥40 Gy.
Guideline: COG LTFU v6.0, Cardiac Section, Table C2.""",
            "source": "fallback_guidelines",
            "page": 2,
        },
        {
            "content": """ENDOCRINE SURVEILLANCE — Cranial/Craniospinal Radiation
Late Effect: Hypothyroidism, growth hormone deficiency, central adrenal insufficiency, precocious puberty, hyperprolactinemia.
Risk Factors: Cranial radiation ≥18 Gy (hypothalamic-pituitary axis), craniospinal radiation, higher doses.
Recommended Surveillance:
- TSH (thyroid stimulating hormone) + free T4: Annually.
- Growth hormone stimulation test or IGF-1: If growth deceleration noted, annually in growing children.
- LH, FSH, estradiol/testosterone: If pubertal concerns arise.
- Fasting glucose and HbA1c: Annually (radiation increases diabetes risk).
- DEXA scan (bone density): Every 2-5 years in adults.
Guideline: COG LTFU v6.0, Endocrine Section, Tables E1-E4.""",
            "source": "fallback_guidelines",
            "page": 3,
        },
        {
            "content": """NEUROLOGICAL/NEUROCOGNITIVE SURVEILLANCE — Cranial Radiation and Intrathecal Methotrexate
Late Effect: Cognitive impairment, learning disabilities, leukoencephalopathy, stroke, peripheral neuropathy.
Risk Factors: Cranial radiation ≥18 Gy, intrathecal methotrexate, younger age at treatment.
Recommended Surveillance:
- Neurocognitive evaluation (psychoeducational testing): At baseline post-treatment, then every 2 years while in school; again before college/vocational transition.
- School performance monitoring: Annually.
- Neurological exam: Annually.
- MRI brain: If neurological symptoms develop.
- Peripheral neuropathy assessment: Annually for vinca alkaloid or platinum exposure.
Guideline: COG LTFU v6.0, Neurological Section, Table N1.""",
            "source": "fallback_guidelines",
            "page": 4,
        },
        {
            "content": """PULMONARY SURVEILLANCE — Bleomycin and Chest/Lung Radiation
Late Effect: Pulmonary fibrosis, restrictive lung disease, reduced diffusion capacity.
Risk Factors: Bleomycin cumulative dose >100 units/m², lung/chest radiation ≥20 Gy, combination of both.
Recommended Surveillance:
- Pulmonary Function Tests (PFTs) including DLCO: Annually for high-risk (bleomycin + lung RT); every 2 years for bleomycin alone.
- Chest X-ray or CT: If pulmonary symptoms develop.
- Avoid supplemental oxygen in non-emergency settings (can precipitate bleomycin lung injury).
Guideline: COG LTFU v6.0, Pulmonary Section, Table P1.""",
            "source": "fallback_guidelines",
            "page": 5,
        },
        {
            "content": """SENSORY SURVEILLANCE — Platinum Agents (Cisplatin, Carboplatin) and Ototoxic Medications
Late Effect: Sensorineural hearing loss (high-frequency), tinnitus, vestibular dysfunction.
Risk Factors: Cisplatin cumulative dose >400 mg/m², carboplatin at high doses, younger age, concurrent ear/brain radiation.
Recommended Surveillance:
- Audiogram (pure tone audiometry): Every 1-2 years. More frequent if hearing aids needed.
- Evaluate for speech/language development impact in young children.
- Ophthalmologic exam: Annually for survivors with eye/orbital radiation.
Guideline: COG LTFU v6.0, Sensory Section, Table S1.""",
            "source": "fallback_guidelines",
            "page": 6,
        },
        {
            "content": """RENAL/URINARY SURVEILLANCE — Platinum Agents, Ifosfamide, Abdominal Radiation
Late Effect: Chronic kidney disease, Fanconi syndrome, hypertension, bladder dysfunction.
Risk Factors: Cisplatin ≥400 mg/m², ifosfamide ≥60 g/m², abdominal/pelvic radiation ≥30 Gy.
Recommended Surveillance:
- Serum creatinine and estimated GFR: Annually.
- Urinalysis with microscopy: Annually (check for proteinuria, hematuria).
- Blood pressure: Annually.
- Serum electrolytes (including magnesium, phosphorus): Annually for high-risk.
- Bladder function assessment: For pelvic radiation survivors.
Guideline: COG LTFU v6.0, Urinary Section, Table U1.""",
            "source": "fallback_guidelines",
            "page": 7,
        },
        {
            "content": """SUBSEQUENT MALIGNANCY SURVEILLANCE — Alkylating Agents, Topoisomerase II Inhibitors, Radiation
Late Effect: Secondary leukemia (AML/MDS), secondary solid tumors within radiation field.
Risk Factors: High-dose alkylating agents (cyclophosphamide, ifosfamide), epipodophyllotoxins (etoposide, teniposide), radiation to any field.
Recommended Surveillance:
- Annual complete blood count (CBC) with differential.
- Breast cancer screening (mammography + breast MRI): Annually starting age 25 or 8 years post chest radiation (whichever is later) for females with chest/mediastinal radiation ≥20 Gy.
- Colonoscopy: Starting age 35 or 10 years post abdominal/pelvic radiation.
- Thyroid ultrasound: Annually for neck radiation ≥25 Gy.
- Skin exam: Annually for radiation field skin surveillance.
Guideline: COG LTFU v6.0, Subsequent Neoplasms Section, Table SN1.""",
            "source": "fallback_guidelines",
            "page": 8,
        },
        {
            "content": """GENERAL HEALTH SURVEILLANCE — All Pediatric Cancer Survivors
Recommended for all survivors regardless of specific treatment:
- Annual comprehensive history and physical exam.
- Complete blood count (CBC): Annually.
- Comprehensive metabolic panel: Annually.
- Fasting lipid panel: Annually starting at age 18 or 2 years post-treatment.
- Fasting glucose / HbA1c: Annually.
- BMI and nutritional assessment: Annually.
- Psychosocial screening (depression, anxiety, PTSD): Annually using validated tools.
- Reproductive health and fertility counseling: As appropriate by age.
- Dental exam: Every 6 months (especially post-radiation).
- Immunization review: Per ACIP schedule; consider revaccination post-transplant.
Guideline: COG LTFU v6.0, General Section.""",
            "source": "fallback_guidelines",
            "page": 9,
        },
        {
            "content": """MUSCULOSKELETAL SURVEILLANCE — Corticosteroids, Radiation, Methotrexate
Late Effect: Osteonecrosis (avascular necrosis), osteoporosis, scoliosis, growth abnormalities, limb length discrepancy.
Risk Factors: High-dose corticosteroids, methotrexate, radiation to spine/bone, amputation or limb-sparing surgery.
Recommended Surveillance:
- DEXA scan (bone mineral density): Every 2 years for high-risk survivors; at age 18 and every 5 years for others.
- MRI of affected joints: If bone pain or limited range of motion (osteonecrosis screening).
- Spine X-ray: Periodically for scoliosis monitoring in radiation survivors.
- Orthopedic consultation: Annually for survivors with limb-sparing surgery or amputation.
Guideline: COG LTFU v6.0, Musculoskeletal Section, Table M1.""",
            "source": "fallback_guidelines",
            "page": 10,
        },
    ]
    return guidelines


if __name__ == "__main__":
    ingest()
