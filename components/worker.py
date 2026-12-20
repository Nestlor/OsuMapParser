import asyncio
from threading import Event
from pathlib import Path
import sys
from PySide6.QtCore import QThread, Signal

from clients.authClient import OsuClient
from clients.Hinaiclient import HinaiClient
from clients.osuCollectorparser import OsuCollectorClient


if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).resolve().parent
else:
    APP_DIR = Path(__file__).resolve().parent.parent

DOWNLOAD_DIR = APP_DIR / "downloads"


class Worker(QThread):
    progress = Signal(str, int, int)
    completed = Signal(object)
    error = Signal(str)
    collection_info = Signal(str, int)

    def __init__(
        self,
        operation: str,
        client_id=None,
        client_secret=None,
        user_id=None,
        maps=None,
        collection_id=None
    ):
        super().__init__()

        self.stop_event = Event()
        self.operation = operation
        self.client_id = client_id
        self.client_secret = client_secret
        self.user_id = user_id
        self.maps = maps or []
        self.collection_id = collection_id

    def run(self):
        try:
            asyncio.run(self.execute())
        except Exception as error:
            self.error.emit(str(error))

    async def execute(self):

        # Osu!Api

        if self.operation in ("connect", "favourites"):

            osu = OsuClient(
                self.client_id,
                self.client_secret
            )

            try:
                await osu.authenticate()

                if self.operation == "connect":
                    self.completed.emit(True)
                    return

                maps = await osu.get_favourites(
                    self.user_id
                )

                self.completed.emit(maps)

            finally:
                await osu.close()

#  ----------------------------------------------------------------------

        # downloading section

        elif self.operation == "download":
            await self.download_maps(maps)

        elif self.operation == "collection":
            collector = OsuCollectorClient()

            try:
                self.progress.emit("Fetching collection...", 0, 0)

                collection = await collector.get_collection(self.collection_id)

                beatmapsets_ids = collector.extract_ids(collection)

                collection_name = collection.get("name", "Unnamed collection")

                self.collection_info.emit(
                    collection_name,
                    len(beatmapsets_ids)
                )

                if not beatmapsets_ids:
                    raise ValueError("This collection does not contain any maps")

                maps = [
                    {"id": beatmapset_id}
                    for beatmapset_id in beatmapsets_ids
                ]

                await self.download_maps(maps)

            finally:
                await collector.close()


#  -----------------------------------------------------------------------

    # downloading func

    async def download_maps(self, maps):

        hinai = HinaiClient()

        downloaded = 0
        skipped = 0
        failed = 0

        total = len(maps)

        try:
            for index, beatmap in enumerate(
                maps,
                start=1
            ):

                if self.stop_event.is_set():
                    break


                beatmapset_id = beatmap["id"]

                destination = (
                    DOWNLOAD_DIR / f"{beatmapset_id}.osz"
                )

                map_id = str(beatmapset_id)

                if (
                    destination.exists()
                    and destination.stat().st_size > 0
                ):
                    skipped += 1

                    self.progress.emit(
                        f"Missed: {map_id}",
                        index,
                        total
                    )

                    continue

                try:
                    await hinai.download(
                        beatmapset_id,
                        destination
                    )

                    downloaded += 1

                    self.progress.emit(
                        f"Downloaded: {map_id}",
                        index,
                        total
                    )

                except Exception as error:
                    failed += 1

                    self.progress.emit(
                        f"Error: {map_id} ({error})",
                        index,
                        total
                    )

            self.completed.emit({
                "downloaded": downloaded,
                "skipped": skipped,
                "failed": failed,
                "stopped": self.stop_event.is_set()
            })

        finally:
            await hinai.close()


    def request_stop(self):
        self.stop_event.set()       