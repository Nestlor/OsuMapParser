
import json
from pathlib import Path

import keyring
from platformdirs import user_config_dir


APP_NAME = "OsuMapParser"
KEYRING_SERVICE = "OsuMapParser"

CONFIG_DIR = Path(user_config_dir(APP_NAME))
CREDENTIALS_FILE = CONFIG_DIR / "credentials.json"


def load_credentials():
    if not CREDENTIALS_FILE.exists():
        return None

    try:
        with CREDENTIALS_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)

        client_id = data.get("client_id")

        if not client_id:
            return None

        client_secret = keyring.get_password(
            KEYRING_SERVICE,
            client_id
        )

        if not client_secret:
            return None

        return client_id, client_secret

    except (OSError, json.JSONDecodeError, keyring.errors.KeyringError):
        return None


def save_credentials(client_id: str, client_secret: str):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    keyring.set_password(
        KEYRING_SERVICE,
        client_id,
        client_secret
    )

    with CREDENTIALS_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            {"client_id": client_id},
            file,
            indent=4
        )


def delete_credentials():
    credentials = load_credentials()

    if credentials is None:
        return

    client_id, _ = credentials

    try:
        keyring.delete_password(KEYRING_SERVICE, client_id)
    except keyring.errors.PasswordDeleteError:
        pass

    if CREDENTIALS_FILE.exists():
        CREDENTIALS_FILE.unlink()
