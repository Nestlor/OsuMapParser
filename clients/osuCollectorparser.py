import httpx

class OsuCollectorClient:
    BASE_URL = "https://osucollector.com/api/collections"

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30, headers={
                                            "User-Agent": "OsuMapParser/1.0",
                                            "Accept": "application/json"
                                        })
        
    async def get_collection(self, collection_id: int):
        if collection_id <= 0:
            raise ValueError("Invalid Collection id")

        url = f"{self.BASE_URL}/{collection_id}"

        response = await self.client.get(url)
        response.raise_for_status()

        try:
            data = response.json()
        except ValueError:
            raise ValueError("OsuCollector returned an invalid json response")

        if not isinstance(data, dict):
            raise ValueError("Unexpected collection response format")

        return data

    def extract_ids(self, collection: dict) -> list[int]:
        beatmapsets = collection.get("beatmapsets", [])

        beatmap_ids = []

        for beatmapset in beatmapsets:
            beatmapset_id = beatmapset.get("id")

            if isinstance(beatmapset_id, int) and beatmapset_id > 0:
                beatmap_ids.append(beatmapset_id)

        return list(dict.fromkeys(beatmap_ids))

    async def close(self):
        await self.client.aclose()