import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

from app.integrations.email_service import EmailService


email_service = EmailService()


sample_issues = [
    {
        "type": "badge_overlap",
        "message": (
            "Text overlaps reserved "
            "award badge zone."
        )
    }
]


email_service.send_validation_email(
    recipient_email="faizan.ahmad12877@gmail.com",
    author_name="Faizan",
    filename="sample_cover.pdf",
    status="REVIEW NEEDED",
    confidence_score=82,
    issues=sample_issues
)

print("\nEMAIL SENT SUCCESSFULLY\n")