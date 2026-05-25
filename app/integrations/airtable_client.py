import os
import json
import logging
import requests

from typing import Dict, Any, List

from dotenv import load_dotenv


# Load environment variables
load_dotenv()


# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AirtableClient:

    def __init__(self):

        self.api_key = os.getenv(
            "AIRTABLE_API_KEY"
        )

        self.base_id = os.getenv(
            "AIRTABLE_BASE_ID"
        )

        self.table_name = os.getenv(
            "AIRTABLE_TABLE_NAME"
        )

        # Validate config
        if not all([
            self.api_key,
            self.base_id,
            self.table_name
        ]):

            raise ValueError(
                "Missing Airtable environment variables."
            )

        # Airtable endpoint
        self.endpoint = (
            f"https://api.airtable.com/v0/"
            f"{self.base_id}/"
            f"{self.table_name}"
        )

        # Headers
        self.headers = {
            "Authorization":
                f"Bearer {self.api_key}",
            "Content-Type":
                "application/json"
        }

        logger.info(
            "Airtable client initialized."
        )

    def insert_validation_result(
        self,
        filename: str,
        status: str,
        confidence_score: int,
        ocr_text_count: int,
        issues: List[Dict[str, Any]],
        annotated_image: str
    ):

        """
        Insert validation result into Airtable
        """

        try:

            # Convert issues list → string
            issues_string = (
                json.dumps(
                    issues,
                    indent=2
                )
                if issues
                else "None"
            )

            # Airtable payload
            payload = {
                "records": [
                    {
                        "fields": {
                            "filename":
                                filename,

                            "status":
                                status,

                            "confidence_score":
                                confidence_score,

                            "ocr_text_count":
                                ocr_text_count,

                            "issues":
                                issues_string,

                            "annotated_image":
                                annotated_image
                        }
                    }
                ]
            }

            logger.info(
                f"Inserting Airtable record "
                f"for: {filename}"
            )

            response = requests.post(
                self.endpoint,
                headers=self.headers,
                json=payload
            )

            response.raise_for_status()

            response_data = response.json()

            logger.info(
                "Airtable insertion successful."
            )

            return response_data

        except requests.exceptions.HTTPError as e:

            logger.error(
                f"Airtable HTTP Error: {e}"
            )

            raise

        except Exception as e:

            logger.error(
                f"Airtable Integration Error: {e}"
            )

            raise