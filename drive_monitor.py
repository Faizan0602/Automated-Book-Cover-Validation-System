import os
import io
import time
import logging

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

from app.core.pipeline import ValidationPipeline


# ====================================
# Logging
# ====================================

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


# ====================================
# Google Drive API Scope
# ====================================

SCOPES = [
    "https://www.googleapis.com/auth/drive.readonly"
]

# ====================================
# YOUR GOOGLE DRIVE FOLDER ID
# ====================================

FOLDER_ID = "1AFUMqmjv8NmuLR7krrPNms2b2WV6Qgs6"

# ====================================
# Local Download Directory
# ====================================

DOWNLOAD_DIR = "uploads"

os.makedirs(DOWNLOAD_DIR, exist_ok=True)


# ====================================
# Authenticate Google Drive
# ====================================

def authenticate_drive():

    creds = None

    if os.path.exists("token.json"):

        creds = Credentials.from_authorized_user_file(
            "token.json",
            SCOPES
        )

    if not creds or not creds.valid:

        if creds and creds.expired and creds.refresh_token:

            creds.refresh(Request())

        else:

            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json",
                SCOPES
            )

            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:

            token.write(creds.to_json())

    service = build(
        "drive",
        "v3",
        credentials=creds
    )

    return service


# ====================================
# Download File
# ====================================

def download_file(service, file_id, file_name):

    request = service.files().get_media(
        fileId=file_id
    )

    file_path = os.path.join(
        DOWNLOAD_DIR,
        file_name
    )

    fh = io.FileIO(file_path, "wb")

    downloader = MediaIoBaseDownload(
        fh,
        request
    )

    done = False

    while not done:

        status, done = downloader.next_chunk()

    logger.info(
        f"Downloaded: {file_name}"
    )

    return file_path


# ====================================
# Monitor Google Drive Folder
# ====================================

def monitor_drive():

    logger.info(
        "Starting Google Drive Monitor..."
    )

    service = authenticate_drive()

    processed_files = set()

    pipeline = ValidationPipeline()

    while True:

        try:

            query = (
                f"'{FOLDER_ID}' in parents "
                f"and trashed = false"
            )

            results = service.files().list(

                q=query,

                fields="files(id, name)"

            ).execute()

            files = results.get(
                "files",
                []
            )

            for file in files:

                file_id = file["id"]

                file_name = file["name"]

                # Skip already processed files

                if file_id in processed_files:

                    continue

                # Support only PDF and PNG/JPG

                if not file_name.lower().endswith(

                    (
                        ".pdf",
                        ".png",
                        ".jpg",
                        ".jpeg"
                    )

                ):

                    continue

                logger.info(
                    f"New file detected: {file_name}"
                )

                # Download file

                local_path = download_file(

                    service,
                    file_id,
                    file_name
                )

                # Run validation pipeline

                results = pipeline.process_cover(
                    local_path
                )

                logger.info(
                    f"Validation complete: {results}"
                )

                processed_files.add(file_id)

            time.sleep(30)

        except Exception as e:

            logger.error(
                f"Drive monitoring failed: {e}"
            )

            time.sleep(10)


# ====================================
# Entry Point
# ====================================

if __name__ == "__main__":

    monitor_drive()