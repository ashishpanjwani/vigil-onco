"""
RAG service: retrieves relevant COG LTFU guideline chunks and uses Claude
to generate a personalized surveillance schedule for a survivor.
"""
import json
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

CHROMA_DIR = Path(__file__).parent.parent / "data" / "chroma"
_vectorstore = None


def _chroma_has_data() -> bool:
    """Return True only if the chroma directory exists and has been populated."""
    if not CHROMA_DIR.exists():
        return False
    # ChromaDB writes a sqlite3 file when populated
    return any(CHROMA_DIR.glob("*.sqlite3")) or any(CHROMA_DIR.glob("chroma.sqlite3"))


def _get_vectorstore():
    global _vectorstore
    if _vectorstore is not None:
        return _vectorstore

    if not _chroma_has_data():
        raise RuntimeError("ChromaDB not populated — run ingest.py first")

    from langchain_community.vectorstores import Chroma
    from langchain_community.embeddings import HuggingFaceEmbeddings

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    _vectorstore = Chroma(
        persist_directory=str(CHROMA_DIR),
        embedding_function=embeddings,
        collection_name="cog_ltfu_guidelines",
    )
    return _vectorstore


def retrieve_guidelines(treatment_history: list, k: int = 8) -> str:
    """Retrieve relevant guideline chunks for a given treatment history."""
    query_parts = []
    for t in treatment_history:
        agent = t.get("agent", "")
        ttype = t.get("type", "")
        site = t.get("site", "")
        dose = t.get("cumulative_dose_mg_m2", "")
        parts = [agent, ttype]
        if site:
            parts.append(f"{site} radiation")
        if dose:
            parts.append(f"{dose} mg/m2")
        query_parts.append(" ".join(p for p in parts if p))

    query = "surveillance screening recommendations for: " + "; ".join(query_parts)

    try:
        vs = _get_vectorstore()
        docs = vs.similarity_search(query, k=k)
        return "\n\n---\n\n".join(d.page_content for d in docs)
    except Exception as e:
        # Vectorstore not built yet — return empty string, Claude will use training knowledge
        print(f"[RAG] Vectorstore not available: {e}. Using Claude knowledge only.")
        return ""


def generate_schedule(survivor: dict) -> list[dict]:
    """
    Given a survivor dict with treatment_history, call Claude to generate
    a personalized surveillance schedule grounded in COG LTFU guidelines.
    Returns a list of screening item dicts.
    """
    import anthropic

    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    treatment_history = survivor.get("treatment_history", [])
    if isinstance(treatment_history, str):
        treatment_history = json.loads(treatment_history)

    guideline_context = retrieve_guidelines(treatment_history)

    treatment_summary = json.dumps(treatment_history, indent=2)

    prompt = f"""You are an expert pediatric oncology survivorship clinician.
Your task is to generate a personalized late-effects surveillance schedule for a childhood cancer survivor based on their treatment history and the COG Long-Term Follow-Up (LTFU) Guidelines v6.0.

SURVIVOR:
- Name: {survivor.get('name')}
- Date of Birth: {survivor.get('dob')}
- Diagnosis: {survivor.get('diagnosis')}
- Treatment History:
{treatment_summary}

RELEVANT COG LTFU GUIDELINE EXCERPTS:
{guideline_context if guideline_context else "Use your training knowledge of COG LTFU v6.0 guidelines."}

Generate a comprehensive surveillance schedule. For each recommended screening test or psychosocial check-in, output a JSON object with these exact fields:
- test_name: string (e.g. "Echocardiogram", "PHQ-9 Depression Screen", "Neurocognitive Evaluation")
- system: string (one of: Cardiac, Endocrine, Neurological, Pulmonary, Sensory, Urinary, Musculoskeletal, Gastrointestinal, Reproductive, General, Subsequent Neoplasms, Psychosocial, Neurocognitive)
- frequency_months: integer (how often in months, e.g. 12 for annual)
- rationale: string (1-2 sentences explaining why this test is needed for this specific survivor)
- guideline_ref: string (e.g. "COG LTFU v6.0 — Cardiac Section")

Be thorough — include all relevant medical screenings AND psychosocial/neurocognitive assessments:
- Always include annual depression and anxiety screening (PHQ-A or PHQ-9 depending on age) for all survivors
- Include neurocognitive evaluation for survivors with cranial radiation, craniospinal radiation, or intrathecal methotrexate
- Include transition readiness assessment for survivors approaching age 16-18
- Include school/academic performance monitoring for school-age survivors with CNS treatment exposure
- Include fear of recurrence and body image screening as part of psychosocial follow-up

Output ONLY a valid JSON array of these objects, no other text."""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = message.content[0].text.strip()

    # Strip markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    try:
        schedule = json.loads(raw)
    except json.JSONDecodeError:
        # Fallback: try to extract JSON array from response
        import re
        match = re.search(r'\[.*\]', raw, re.DOTALL)
        if match:
            schedule = json.loads(match.group())
        else:
            schedule = []

    return schedule


def query_cohort(question: str, survivors: list[dict]) -> str:
    """
    Answer a natural language question about the survivor cohort.
    E.g. "Which patients need cardiac screening this quarter?"
    """
    import anthropic

    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    # Build a cohort summary for context
    cohort_lines = []
    for s in survivors:
        overdue = [sc for sc in s.get("screenings", []) if sc.get("status") == "overdue"]
        upcoming = [sc for sc in s.get("screenings", []) if sc.get("status") == "upcoming"]
        overdue_str = ", ".join(sc["test_name"] for sc in overdue) if overdue else "none"
        upcoming_str = ", ".join(sc["test_name"] for sc in upcoming) if upcoming else "none"
        cohort_lines.append(
            f"- {s['name']} (DOB: {s['dob']}, Dx: {s['diagnosis']}): "
            f"OVERDUE: {overdue_str} | UPCOMING: {upcoming_str}"
        )

    cohort_context = "\n".join(cohort_lines)
    today = __import__('datetime').date.today().isoformat()

    prompt = f"""You are Vigil, an AI assistant for pediatric cancer survivorship clinic coordinators.
Today's date is {today}.

SURVIVOR COHORT:
{cohort_context}

COORDINATOR QUESTION: {question}

Answer concisely and directly. If the question asks who needs a specific screening, list the relevant survivor names clearly.
Use plain language — you're helping a busy clinic coordinator triage their workload."""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )

    return message.content[0].text.strip()
