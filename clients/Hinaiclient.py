
import httpx
import aiofiles

from pathlib import Path


class HinaiClient:
    BASE_URL = "https://mirror.hinamizawa.ai"

    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=60,
            headers={
                "User-Agent": "osu-downloader/0.1"
            }
        )

    async def download(
        self,
        beatmapset_id: int,
        destination: Path
    ) -> Path:

        if beatmapset_id <= 0:
            raise ValueError("Invalid BeatmapSet id")

        url = f"{self.BASE_URL}/api/v1/hinai/d/{beatmapset_id}"

        destination.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        temp_path = destination.with_suffix(".part")

        try:
            async with self.client.stream("GET", url) as response:
                response.raise_for_status()

                content_type = response.headers.get(
                    "content-type",
                    ""
                )

                if "text/html" in content_type.lower():
                    raise ValueError(
                        "Server returned HTML instead of osz"
                    )

                async with aiofiles.open(temp_path, "wb") as file:
                    async for chunk in response.aiter_bytes():
                        await file.write(chunk)

                temp_path.replace(destination)

                return destination

        except Exception:
            if temp_path.exists():
                temp_path.unlink()

            raise

    async def close(self):
        await self.client.aclose()
