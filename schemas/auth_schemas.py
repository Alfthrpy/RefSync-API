from pydantic import BaseModel, Field
from typing import Optional, Literal

# --- Skema untuk Response ---

class UserProfileSchema(BaseModel):
    """Skema data dasar profil pengguna."""
    id: str = Field(..., description="ID unik pengguna dari Mendeley.")
    name: str = Field(..., description="Nama tampilan pengguna.")

class AuthCallbackResponse(BaseModel):
    """Skema response setelah callback otentikasi berhasil."""
    message: str = Field(default="Mendeley authentication successful")
    user: UserProfileSchema
    token_status: str = Field(default="stored", description="Status token, tidak diekspos ke klien.")

class AuthStatusResponse(BaseModel):
    """Skema response untuk endpoint status koneksi."""
    status: Literal["connected", "disconnected"] = Field(..., description="Status koneksi ke Mendeley.")
    expires_in: Optional[int] = Field(None, description="Waktu kedaluwarsa token dalam detik (jika terhubung).")