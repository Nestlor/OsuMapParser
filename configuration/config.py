import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

USER_ID = int(os.getenv("OSU_USER_ID", "0"))

if USER_ID <= 0:
    raise ValueError("Invalid OSU_USER_ID")
