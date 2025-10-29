from fastapi import APIRouter, HTTPException, Depends

# --- Impor skema Pydantic ---
from schemas.reference_schemas import BibtexImportRequest, BibtexImportResponse, SuccessResult, FailedResult

import httpx
import bibtexparser

from core.cache_store import get_user_token
from utils.parse_bibtex import parse_bibtex_entry_to_mendeley

# Ganti nama dan tambahkan prefix/tags untuk organisasi yang lebih baik
router = APIRouter()

MENDELEY_API_BASE = "https://api.mendeley.com"


@router.post(
    "/import",
    summary="Impor Referensi dari BibTeX",
    response_model=BibtexImportResponse
)
async def import_reference(payload: BibtexImportRequest):
    """
    Mengimpor satu atau lebih entri BibTeX ke perpustakaan Mendeley pengguna.

    Endpoint ini melakukan:
    1. Mem-parsing string BibTeX menjadi beberapa entri.
    2. Mengambil token otentikasi pengguna dari cache.
    3. Mengonversi setiap entri ke format JSON Mendeley.
    4. Mengirim setiap entri ke API Mendeley satu per satu.
    5. Mengembalikan hasil status (sukses/gagal) untuk setiap entri.
    """
    # 1. Parsing BibTeX
    try:
        bib_database = bibtexparser.loads(payload.bibtex_text)
        entries = bib_database.entries
        if not entries:
            raise HTTPException(status_code=400, detail="Tidak ada entri BibTeX yang valid ditemukan.")
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Format BibTeX tidak valid: {str(e)}")

    # 2. Ambil Token Pengguna
    user_token = get_user_token(payload.user_id)
    if not user_token or not user_token.get("access_token"):
        raise HTTPException(status_code=401, detail="Pengguna tidak terotentikasi atau token tidak valid.")
    
    access_token = user_token["access_token"]
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/vnd.mendeley-document.1+json",
        "Accept": "application/vnd.mendeley-document.1+json"
    }

    # 3. Proses dan Kirim Setiap Entri
    import_results = []
    async with httpx.AsyncClient() as client:
        for entry in entries:
            doc_payload = parse_bibtex_entry_to_mendeley(entry)
            title = doc_payload.get("title")

            try:
                print(doc_payload)
                response = await client.post(
                    f"{MENDELEY_API_BASE}/documents",
                    headers=headers,
                    json=doc_payload
                )
                
                if response.status_code == 201:
                    import_results.append(
                        SuccessResult(
                            status="success",
                            doc=title,
                            mendeley_id=response.json().get("id")
                        )
                    )
                else:
                    import_results.append(
                        FailedResult(
                            status="failed",
                            doc=title,
                            error_code=response.status_code,
                            error_details=response.text
                        )
                    )
            except Exception as e:
                 import_results.append(
                    FailedResult(
                        status="failed",
                        doc=title,
                        error_code="CLIENT_ERROR",
                        error_details=str(e)
                    )
                )

    return BibtexImportResponse(results=import_results)