import httpx
from core.config import settings

MENDELEY_AUTH_URL = "https://api.mendeley.com/oauth/authorize"
MENDELEY_TOKEN_URL = "https://api.mendeley.com/oauth/token"

class MendeleyService:
    @staticmethod
    async def exchange_code_for_token(code: str) -> dict:
        """Tukar authorization code jadi access token"""
        data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": settings.MENDELEY_REDIRECT_URI,
            "client_id": settings.MENDELEY_CLIENT_ID,
            "client_secret": settings.MENDELEY_CLIENT_SECRET,
        }
        async with httpx.AsyncClient() as client:
            response = await client.post(MENDELEY_TOKEN_URL, data=data)
            response.raise_for_status()
            return response.json()

    @staticmethod
    async def get_user_profile(access_token: str) -> dict:
        """Ambil info user dari Mendeley"""
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                "https://api.mendeley.com/profiles/me",
                headers={"Authorization": f"Bearer {access_token}"}
            )
            resp.raise_for_status()
            return resp.json()
