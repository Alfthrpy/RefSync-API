from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse
from urllib.parse import urlencode
import secrets

from schemas.auth_schemas import AuthCallbackResponse, AuthStatusResponse

from core.config import settings
from core.cache_store import save_user_token, get_user_token
from services.mendeley_services import MendeleyService

# Ganti nama router agar lebih spesifik
router = APIRouter()

MENDELEY_AUTH_URL = "https://api.mendeley.com/oauth/authorize"

# CATATAN: Untuk produksi, gunakan Redis atau database untuk menyimpan state
# agar berfungsi di lebih dari satu instance aplikasi.
STATE_STORE = {}

@router.get("/login", summary="Redirect ke Halaman Login Mendeley")
def login_to_mendeley():
    """
    Menginisiasi alur otentikasi OAuth2.

    Endpoint ini men-generate 'state' unik untuk proteksi CSRF
    dan mengarahkan pengguna ke halaman otorisasi Mendeley.
    """
    state = secrets.token_urlsafe(16)
    STATE_STORE[state] = True  # Simpan state untuk verifikasi nanti

    params = {
        "client_id": settings.MENDELEY_CLIENT_ID,
        "redirect_uri": settings.MENDELEY_REDIRECT_URI,
        "response_type": "code",
        "scope": "all",
        "state": state
    }
    auth_url = f"{MENDELEY_AUTH_URL}?{urlencode(params)}"
    return RedirectResponse(auth_url)

@router.get(
    "/callback",
    summary="Menangani Callback dari Mendeley",
    response_model=AuthCallbackResponse
)
async def mendeley_callback(code: str, state: str):
    """
    Menerima 'code' otorisasi dari Mendeley setelah pengguna login.

    Endpoint ini melakukan:
    1. Memverifikasi 'state' untuk mencegah serangan CSRF.
    2. Menukar 'code' dengan 'access_token'.
    3. Mengambil profil pengguna dari Mendeley.
    4. Menyimpan token ke cache yang terasosiasi dengan user_id.
    """
    if state not in STATE_STORE:
        raise HTTPException(status_code=400, detail="Invalid state parameter for CSRF protection.")
    del STATE_STORE[state]

    token_data = await MendeleyService.exchange_code_for_token(code)
    access_token = token_data.get("access_token")
    if not access_token:
        raise HTTPException(status_code=500, detail="Failed to retrieve access token from Mendeley.")

    user_profile = await MendeleyService.get_user_profile(access_token)
    user_id = user_profile.get("id")
    if not user_id:
        raise HTTPException(status_code=500, detail="Could not retrieve user ID from Mendeley profile.")
    save_user_token(user_id, token_data)
    return {
        "user": {"id": user_id, "name": user_profile.get("display_name")},
        "token_status": "stored"
    }

@router.get(
    "/status/{user_id}",
    summary="Cek Status Koneksi Pengguna",
    response_model=AuthStatusResponse
)
def get_auth_status(user_id: str):
    """
    Memeriksa apakah pengguna dengan 'user_id' tertentu masih memiliki
    token Mendeley yang valid di sistem.
    """
    token_data = get_user_token(user_id)
    if token_data and token_data.get("access_token"):
        return {"status": "connected", "expires_in": token_data.get("expires_in")}

    return {"status": "disconnected"}