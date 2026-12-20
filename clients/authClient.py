import httpx


class OsuClient:
    BASE_URL = "https://osu.ppy.sh/api/v2"
    TOKEN_URL = "https://osu.ppy.sh/oauth/token"

    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret

        self.access_token = None

        self.client = httpx.AsyncClient(
            timeout=30
        )

    async def authenticate(self):
        response = await self.client.post(
            self.TOKEN_URL,
            json={
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "grant_type": "client_credentials",
                "scope": "public"
            }
        )

        response.raise_for_status()

        data = response.json()
        self.access_token = data["access_token"]

        return self.access_token

    def _get_headers(self):
        if not self.access_token:
            raise RuntimeError("Client is not authenticated")

        return {
            "Authorization": f"Bearer {self.access_token}",
            "Accept": "application/json"
        }

    async def get_favourites(self, user_id: int):
        if user_id <= 0:
            raise ValueError("Invalid osu! User ID")

        beatmaps = []
        offset = 0
        limit = 100

        while True:
            response = await self.client.get(
                f"{self.BASE_URL}/users/{user_id}/beatmapsets/favourite",
                headers=self._get_headers(),
                params={
                    "limit": limit,
                    "offset": offset
                }
            )

            response.raise_for_status()

            data = response.json()

            if not data:
                break

            beatmaps.extend(data)

            if len(data) < limit:
                break

            offset += limit

        return beatmaps

    async def close(self):
        await self.client.aclose()
