
import os
import cv2
import logging

from typing import Dict, Any, Tuple, Optional

from app.services.ocr_service import OCRService
from app.validators.layout_validator import LayoutValidator
from app.utils.annotation import AnnotationEngine
from app.utils.pdf_processor import PDFProcessor

from app.integrations.airtable_client import AirtableClient
from app.integrations.email_service import EmailService


# ====================================
# Logging
# ====================================

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


class ValidationPipeline:

    """
    Unified Automated Book Cover Validation Pipeline
    """

    def __init__(
        self,
        badge_zone: Optional[
            Tuple[int, int, int, int]
        ] = None
    ):

        logger.info(
            "Initializing Validation Pipeline..."
        )

        self.badge_zone = badge_zone

        # ====================================
        # Core Engines
        # ====================================

        self.pdf_processor = PDFProcessor()

        self.ocr_service = OCRService()

        self.annotator = AnnotationEngine(
            output_dir="outputs/"
        )

        # ====================================
        # Integrations
        # ====================================

        self.airtable_client = AirtableClient()

        self.email_service = EmailService()

    def process_cover(
        self,
        file_path: str
    ) -> Dict[str, Any]:

        """
        Main pipeline execution
        """

        try:

            logger.info(
                f"Starting pipeline for: {file_path}"
            )

            # ====================================
            # Validate File
            # ====================================

            if not os.path.exists(file_path):

                raise FileNotFoundError(
                    f"File not found: {file_path}"
                )

            # ====================================
            # Detect File Type
            # ====================================

            ext = os.path.splitext(
                file_path
            )[1].lower()

            # ====================================
            # PDF Processing
            # ====================================

            if ext == ".pdf":

                logger.info(
                    "PDF detected. Converting..."
                )

                image_path = (
                    self.pdf_processor
                    .convert_pdf_to_image(file_path)
                )

            # ====================================
            # Image Processing
            # ====================================

            elif ext in [
                ".png",
                ".jpg",
                ".jpeg"
            ]:

                logger.info(
                    "Image detected."
                )

                image_path = file_path

            else:

                raise ValueError(
                    f"Unsupported file type: {ext}"
                )

            # ====================================
            # OCR Engine
            # ====================================

            logger.info(
                "Running OCR Engine..."
            )

            ocr_results = (
                self.ocr_service
                .process_image(image_path)
            )

            # ====================================
            # Dynamic Image Dimensions
            # ====================================

            try:

                img = cv2.imread(image_path)

                if img is None:

                    raise ValueError(
                        f"Could not read image: {image_path}"
                    )

                actual_height, actual_width = (
                    img.shape[:2]
                )

                logger.info(
                    f"Detected dimensions: "
                    f"{actual_width}x{actual_height}"
                )

            except Exception as e:

                logger.warning(
                    f"Failed to extract dimensions. "
                    f"Using fallback values. Error: {e}"
                )

                actual_width = 1000
                actual_height = 1600

            # ====================================
            # Validation Engine
            # ====================================

            logger.info(
                "Running Validation Engine..."
            )

            validator = LayoutValidator(
                image_width=actual_width,
                image_height=actual_height
            )

            validation_results = (
                validator.validate_layout(
                    ocr_results
                )
            )

            validation_status = (
                validation_results["status"]
            )

            issues = (
                validation_results["issues"]
            )

            # ====================================
            # USE VALIDATOR CONFIDENCE SCORE
            # ====================================

            confidence_score = (
                validation_results[
                    "confidence_score"
                ]
            )

            # ====================================
            # Annotation Engine
            # ====================================

            logger.info(
                "Running Annotation Engine..."
            )

            annotated_image = (
                self.annotator.annotate(
                    image_path=image_path,
                    ocr_results=ocr_results,
                    validation_issues=issues,
                    badge_zone=self.badge_zone
                )
            )

            # ====================================
            # Final Response
            # ====================================

            response = {

                "status":
                    validation_status,

                "confidence_score":
                    confidence_score,

                "issues":
                    issues,

                "annotated_image":
                    annotated_image,

                "ocr_text_count":
                    len(ocr_results)
            }

            # ====================================
            # Airtable Logging
            # ====================================

            logger.info(
                "Logging to Airtable..."
            )

            try:

                self.airtable_client.insert_validation_result(

                    filename=os.path.basename(
                        file_path
                    ),

                    status=validation_status,

                    confidence_score=confidence_score,

                    ocr_text_count=len(
                        ocr_results
                    ),

                    issues=issues,

                    annotated_image=annotated_image
                )

            except Exception as e:

                logger.error(
                    f"Airtable logging failed: {e}"
                )

            # ====================================
            # Email Notification
            # ====================================

            logger.info(
                "Sending email notification..."
            )

            try:

                self.email_service.send_validation_email(

                    recipient_email=
                    "faizan.ahmad12877@gmail.com",

                    author_name=
                    "Faizan",

                    filename=os.path.basename(
                        file_path
                    ),

                    status=validation_status,

                    confidence_score=
                    confidence_score,

                    issues=issues
                )

            except Exception as e:

                logger.error(
                    f"Email notification failed: {e}"
                )

            logger.info(
                "Pipeline completed successfully."
            )

            return response

        except Exception as e:

            logger.error(
                f"Pipeline failed: {e}"
            )

            raise RuntimeError(
                f"Validation pipeline error: {e}"
            )

