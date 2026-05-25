import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

from app.integrations.airtable_client import AirtableClient


client = AirtableClient()

response = client.insert_validation_result(
    filename="test_cover.png",
    status="PASS",
    confidence_score=98,
    ocr_text_count=31,
    issues=[],
    annotated_image="outputs/test.png"
)

print("\nAIRTABLE RESPONSE:\n")

print(response)