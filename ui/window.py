from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QListWidget,
    QProgressBar,
    QTextEdit,
    QGroupBox,
)


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("OsuMapParser")
        self.setMinimumSize(750, 650)

        self.init_ui()
        self.apply_styles()

    def init_ui(self):

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)

        # OAuth

        oauth_group = QGroupBox("osu! OAuth")
        oauth_layout = QVBoxLayout(oauth_group)

        self.client_id_input = QLineEdit()
        self.client_id_input.setPlaceholderText("Client ID")

        self.client_secret_input = QLineEdit()
        self.client_secret_input.setPlaceholderText("Client Secret")
        self.client_secret_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.connect_button = QPushButton("Connect to osu!")

        oauth_layout.addWidget(self.client_id_input)
        oauth_layout.addWidget(self.client_secret_input)
        oauth_layout.addWidget(self.connect_button)

        main_layout.addWidget(oauth_group)

        # User favourites

        user_group = QGroupBox("osu! User")
        user_layout = QHBoxLayout(user_group)

        self.user_id_input = QLineEdit()
        self.user_id_input.setPlaceholderText("osu! User ID")

        self.favourites_button = QPushButton("Get favourites")

        user_layout.addWidget(self.user_id_input)
        user_layout.addWidget(self.favourites_button)

        main_layout.addWidget(user_group)

        # osu!Collector

        collector_group = QGroupBox("osu!Collector")
        collector_layout = QVBoxLayout(collector_group)

        self.collection_id_input = QLineEdit()
        self.collection_id_input.setPlaceholderText("Collection ID")

        self.download_collection_button = QPushButton(
            "Download collection"
        )

        self.collection_info_label = QLabel(
            "No collection selected"
        )

        collector_layout.addWidget(self.collection_id_input)
        collector_layout.addWidget(self.download_collection_button)
        collector_layout.addWidget(self.collection_info_label)

        main_layout.addWidget(collector_group)

        # Maps

        main_layout.addWidget(QLabel("Beatmaps:"))

        self.maps_list = QListWidget()
        main_layout.addWidget(self.maps_list)

        # Download

        self.download_button = QPushButton("Download all maps")
        main_layout.addWidget(self.download_button)

        # Progress

        self.progress_bar = QProgressBar()
        main_layout.addWidget(self.progress_bar)

        # Logs

        main_layout.addWidget(QLabel("Activity log:"))

        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)

        main_layout.addWidget(self.log_output)

    def apply_styles(self):

        self.setStyleSheet("""
            QMainWindow {
                background-color: #202027;
            }

            QWidget {
                color: #eeeeee;
                font-size: 13px;
            }

            QGroupBox {
                border: 1px solid #454550;
                border-radius: 8px;
                margin-top: 10px;
                padding: 10px;
                font-weight: bold;
            }

            QLineEdit {
                background-color: #30303a;
                border: 1px solid #50505c;
                border-radius: 5px;
                padding: 8px;
            }

            QPushButton {
                background-color: #e85b9c;
                border: none;
                border-radius: 5px;
                padding: 9px;
                color: white;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #f276ad;
            }

            QPushButton:disabled {
                background-color: #555560;
                color: #aaaaaa;
            }

            QListWidget {
                background-color: #30303a;
                border: 1px solid #454550;
                border-radius: 5px;
            }

            QTextEdit {
                background-color: #25252e;
                border: 1px solid #454550;
                border-radius: 5px;
            }

            QProgressBar {
                border: 1px solid #454550;
                border-radius: 5px;
                text-align: center;
                background-color: #30303a;
            }

            QProgressBar::chunk {
                background-color: #e85b9c;
                border-radius: 5px;
            }
        """)

    # Display methods

    def log(self, message: str):
        self.log_output.append(message)

    def set_progress(self, current: int, total: int):

        if total > 0:
            self.progress_bar.setValue(
                int(current / total * 100)
            )

    def set_buttons_enabled(self, enabled: bool):

        self.connect_button.setEnabled(enabled)
        self.favourites_button.setEnabled(enabled)
        self.download_collection_button.setEnabled(enabled)

        self.download_button.setEnabled(
            enabled and self.maps_list.count() > 0
        )

    def show_maps(self, maps: list):

        self.maps_list.clear()

        for beatmap in maps:

            artist = beatmap.get("artist", "Unknown artist")
            title = beatmap.get("title", "Unknown title")
            beatmapset_id = beatmap.get("id")

            self.maps_list.addItem(
                f"{artist} - {title} [{beatmapset_id}]"
            )

        self.download_button.setEnabled(bool(maps))

    def show_collection_info(self, name: str, count: int):

        self.collection_info_label.setText(
            f"{name} | {count} beatmaps"
        )
