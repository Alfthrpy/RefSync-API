from pydantic import BaseModel, Field
from typing import List, Optional, Union, Literal

# --- Skema untuk Request Body ---

class BibtexImportRequest(BaseModel):
    """Skema untuk body permintaan impor BibTeX."""
    user_id: str = Field(..., description="ID pengguna yang terotentikasi di sistem Anda.")
    bibtex_text: str = Field(..., description="String mentah yang berisi satu atau lebih entri BibTeX.")

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "677ea23f-7de8-37f8-8223-6dab45dd3f93",
                "bibtex_text": "@article{alon2009,\n  author = {Alon, Uri},\n  title = {How To Choose a Good Scientific Problem},\n  journal = {Molecular Cell},\n  year = {2009},\n  doi = {10.1016/j.molcel.2009.09.013}\n}"
            }
        }

# --- Skema untuk Response Body ---

class SuccessResult(BaseModel):
    """Hasil untuk satu entri yang berhasil diimpor."""
    status: Literal["success"]
    doc: Optional[str] = Field(None, description="Judul dokumen yang diimpor.")
    mendeley_id: str = Field(..., description="ID unik dokumen di Mendeley setelah impor.")

class FailedResult(BaseModel):
    """Hasil untuk satu entri yang gagal diimpor."""
    status: Literal["failed"]
    doc: Optional[str] = Field(None, description="Judul dokumen yang gagal diimpor.")
    error_code: Union[int, str] = Field(..., description="Kode status HTTP atau kode error internal.")
    error_details: str = Field(..., description="Detail pesan error dari API Mendeley atau server.")

# Union type untuk memungkinkan salah satu dari dua hasil di atas
ImportResult = Union[SuccessResult, FailedResult]

class BibtexImportResponse(BaseModel):
    """Skema response utama yang berisi daftar hasil impor."""
    results: List[ImportResult] = Field(..., description="Daftar hasil untuk setiap entri BibTeX yang diproses.")