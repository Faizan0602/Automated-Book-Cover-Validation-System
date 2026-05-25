import os
import smtplib
import logging

from typing import List, Dict, Any

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from dotenv import load_dotenv


# Load environment variables
load_dotenv()


# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmailService:

    def __init__(self):

        self.smtp_server = "smtp.gmail.com"

        self.smtp_port = 587

        self.sender_email = os.getenv(
            "EMAIL_ADDRESS"
        )

        self.sender_password = os.getenv(
            "EMAIL_APP_PASSWORD"
        )

        if not self.sender_email \
           or not self.sender_password:

            raise ValueError(
                "Missing email credentials."
            )

        logger.info(
            "Email service initialized."
        )

    def _generate_pass_email(
        self,
        author_name: str,
        filename: str,
        confidence_score: int
    ):

        return f"""
        <html>
            <body>

                <h2>
                    Hello {author_name},
                </h2>

                <p>
                    Great news!
                </p>

                <p>
                    Your book cover
                    <b>{filename}</b>
                    has successfully passed
                    our automated validation
                    process.
                </p>

                <p>
                    <b>
                        Confidence Score:
                    </b>
                    {confidence_score}%
                </p>

                <p>
                    No critical layout
                    issues were detected.
                </p>

                <p>
                    Your cover is ready
                    for the next stage
                    of publishing.
                </p>

                <br>

                <p>
                    Best regards,
                </p>

                <p>
                    <b>
                        BookLeaf Publishing
                    </b>
                </p>

            </body>
        </html>
        """

    def _generate_review_email(
        self,
        author_name: str,
        filename: str,
        confidence_score: int,
        issues: List[Dict[str, Any]]
    ):

        issue_html = ""

        for issue in issues:

            issue_html += f"""
            <li>
                ❌
                <b>{issue['type']}</b>
                —
                {issue['message']}
            </li>
            """

        return f"""
        <html>
            <body>

                <h2>
                    Hello {author_name},
                </h2>

                <p>
                    Your submitted book cover
                    <b>{filename}</b>
                    requires additional review.
                </p>

                <p>
                    <b>
                        Confidence Score:
                    </b>
                    {confidence_score}%
                </p>

                <h3>
                    Detected Issues:
                </h3>

                <ul>
                    {issue_html}
                </ul>

                <h3>
                    Correction Instructions:
                </h3>

                <ul>
                    <li>
                        Ensure all text stays
                        outside the reserved
                        award badge zone.
                    </li>

                    <li>
                        Maintain proper safe
                        margins from borders.
                    </li>

                    <li>
                        Ensure text alignment
                        remains clear and readable.
                    </li>
                </ul>

                <p>
                    Please revise the cover
                    and resubmit it for validation.
                </p>

                <br>

                <p>
                    Best regards,
                </p>

                <p>
                    <b>
                        BookLeaf Publishing
                    </b>
                </p>

            </body>
        </html>
        """

    def send_validation_email(
        self,
        recipient_email: str,
        author_name: str,
        filename: str,
        status: str,
        confidence_score: int,
        issues: List[Dict[str, Any]]
    ):

        """
        Send validation email
        """

        try:

            # Email object
            message = MIMEMultipart(
                "alternative"
            )

            message["From"] = (
                self.sender_email
            )

            message["To"] = (
                recipient_email
            )

            # PASS
            if status == "PASS":

                message["Subject"] = (
                    f"Book Cover Approved - "
                    f"{filename}"
                )

                html_body = (
                    self._generate_pass_email(
                        author_name,
                        filename,
                        confidence_score
                    )
                )

            # REVIEW NEEDED
            else:

                message["Subject"] = (
                    f"Book Cover Review Needed - "
                    f"{filename}"
                )

                html_body = (
                    self._generate_review_email(
                        author_name,
                        filename,
                        confidence_score,
                        issues
                    )
                )

            # Attach HTML
            message.attach(
                MIMEText(
                    html_body,
                    "html"
                )
            )

            logger.info(
                f"Sending email to "
                f"{recipient_email}"
            )

            # SMTP connection
            with smtplib.SMTP(
                self.smtp_server,
                self.smtp_port
            ) as server:

                server.starttls()

                server.login(
                    self.sender_email,
                    self.sender_password
                )

                server.sendmail(
                    self.sender_email,
                    recipient_email,
                    message.as_string()
                )

            logger.info(
                "Email sent successfully."
            )

            return True

        except Exception as e:

            logger.error(
                f"Email Error: {e}"
            )

            raise