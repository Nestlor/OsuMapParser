from PySide6.QtWidgets import QMessageBox

from components.worker import Worker

from configuration.credentials import (
    load_credentials,
    save_credentials
)


class AppController:

    def __init__(self, window):

        self.window = window
        self.worker = None

        self.beatmaps = []

        self.client_id = None
        self.client_secret = None

        self.connect_signals()
        self.load_saved_credentials()

    def connect_signals(self):

        self.window.connect_button.clicked.connect(
            self.connect_osu
        )

        self.window.favourites_button.clicked.connect(
            self.get_favourites
        )

        self.window.download_button.clicked.connect(
            self.download_maps
        )

        self.window.download_collection_button.clicked.connect(
            self.download_collection
        )

    def load_saved_credentials(self):

        credentials = load_credentials()

        if credentials is None:
            self.window.log("OAuth credentials have not been saved yet.")
            return

        self.client_id, self.client_secret = credentials

        self.window.client_id_input.setText(
            self.client_id
        )

        self.window.client_secret_input.setPlaceholderText(
            "Client Secret saved"
        )

        self.window.log("Saved OAuth credentials found.")

    def get_credentials(self):

        client_id = self.window.client_id_input.text().strip()

        client_secret = self.window.client_secret_input.text().strip()

        if not client_secret:
            client_secret = self.client_secret or ""

        if not client_id or not client_secret:
            QMessageBox.warning(
                self.window,
                "Error",
                "Please enter your Client ID and Client Secret."
            )
            return None

        return client_id, client_secret

    def save_current_credentials(self):

        credentials = self.get_credentials()

        if credentials is None:
            return

        client_id, client_secret = credentials

        save_credentials(client_id, client_secret)

        self.client_id = client_id
        self.client_secret = client_secret

        self.window.client_secret_input.clear()

        self.window.client_secret_input.setPlaceholderText(
            "Client Secret saved"
        )

        self.window.log("OAuth credentials saved.")

    # Worker

    def start_worker(self, worker):

        if self.worker is not None and self.worker.isRunning():
            return

        self.worker = worker

        self.window.set_buttons_enabled(False)

        worker.progress.connect(self.on_progress)
        worker.completed.connect(self.on_completed)
        worker.error.connect(self.on_error)
        worker.finished.connect(self.on_finished)

        worker.start()

    def on_finished(self):

        self.window.set_buttons_enabled(True)
        self.worker = None

    def on_progress(self, message, current, total):

        self.window.log(message)
        self.window.set_progress(current, total)

    def on_error(self, message):

        self.window.log(f"Error: {message}")

        QMessageBox.critical(
            self.window,
            "Error",
            message
        )

    def on_collection_info(self, name, count):

        self.window.show_collection_info(name, count)

        self.window.log(f"Collection loaded: {name} ({count} beatmapsets)")

    def on_completed(self, result):

        if isinstance(result, list):

            self.beatmaps = result

            self.window.show_maps(result)

            self.window.log(
                f"Beatmaps retrieved: {len(result)}"
            )

        elif isinstance(result, dict):

            self.window.log("Download completed.")

            self.window.log(
                f"Downloaded: {result['downloaded']}"
            )

            self.window.log(
                f"Skipped: {result['skipped']}"
            )

            self.window.log(
                f"Failed: {result['failed']}"
            )

            self.window.set_progress(1, 1)

        elif result is True:

            try:
                self.save_current_credentials()

                self.window.log(
                    "Successfully connected to the osu! API."
                )

            except Exception as error:
                self.on_error(str(error))


    def connect_osu(self):

        credentials = self.get_credentials()

        if credentials is None:
            return

        client_id, client_secret = credentials

        self.window.log("Connecting to the osu! API...")

        worker = Worker(
            operation="connect",
            client_id=client_id,
            client_secret=client_secret
        )

        self.start_worker(worker)

    def get_favourites(self):

        credentials = self.get_credentials()

        if credentials is None:
            return

        user_id = self.window.user_id_input.text().strip()

        if not user_id.isdigit() or int(user_id) <= 0:
            QMessageBox.warning(
                self.window,
                "Error",
                "Please enter a valid osu! User ID."
            )
            return

        client_id, client_secret = credentials

        self.window.log("Fetching favourite beatmaps...")

        worker = Worker(
            operation="favourites",
            client_id=client_id,
            client_secret=client_secret,
            user_id=int(user_id)
        )

        self.start_worker(worker)

    def download_maps(self):

        if not self.beatmaps:
            return

        self.window.set_progress(0, 1)
        self.window.log("Starting beatmap downloads...")

        worker = Worker(
            operation="download",
            maps=self.beatmaps
        )

        self.start_worker(worker)

    def download_collection(self):
        collection_id = self.window.collection_id_input.text().strip()

        if not collection_id.isdigit() or int(collection_id) <= 0:
            QMessageBox.warning(
                self.window,
                "Error," "Please enter a valid Collection id"
            )
            return

        self.window.set_progress(0, 1)

        self.window.log(f"Starting download of collection {collection_id}...")

        worker = Worker(operation="collection", collection_id=int(collection_id))

        self.start_worker(worker)

    def stop_download(self):
        if self.worker and self.worker.isRunning():
            self.worker.request_stop()

            self.window.stop_button.setEnabled(False)

            self.on_progress(
                "Stopping after current download...",
                0,
                0
            )