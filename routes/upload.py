from fastapi import APIRouter, UploadFile, File, Request, HTTPException
from services.file_service import extract_and_read_files
from services.summarization_service import summarize_codebase
from services.impact_service import analyze_requirement
from services.report_service import generate_report

router = APIRouter()

@router.post("/analyze")
async def analyze_requirement_endpoint(request: Request, file: UploadFile = File(None)):
    """
    Works with Postman form-data reliably.
    Reads both 'requirement' (text) and 'file' (ZIP) manually from the request.
    """

    try:
        # 🔍 Read all incoming form data manually
        form = await request.form()
        requirement = form.get("requirement")
        print("🧠 Incoming form keys:", list(form.keys()))
        print("🧠 Requirement:", requirement)
        print("🧠 File:", file.filename if file else "No file")

        if not requirement:
            raise HTTPException(status_code=400, detail="Requirement text missing.")
        if not file:
            raise HTTPException(status_code=400, detail="ZIP file missing.")

        # 1️⃣ Extract code from the uploaded ZIP
        raw_code = extract_and_read_files(file)

        # 2️⃣ Summarize the code (Mistral)
        summaries = summarize_codebase(raw_code)

        # 3️⃣ Run impact reasoning (Mistral + DeepSeek)
        reasoning_result = analyze_requirement(requirement, summaries)

        # 4️⃣ Generate and return final AI report
        final_report = generate_report(reasoning_result)
        print("✅ Report generated successfully.")
        return final_report

    except HTTPException as he:
        print(f"⚠️  HTTP error: {he.detail}")
        raise he
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
