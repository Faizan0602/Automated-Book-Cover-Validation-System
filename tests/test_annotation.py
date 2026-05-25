import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

import cv2

from app.services.ocr_service import OCRService
from app.validators.layout_validator import LayoutValidator
from app.utils.annotation import AnnotationEngine
from app.utils.pdf_processor import PDFProcessor


test_dir = "test_images"

supported_extensions = (
    ".png",
    ".jpg",
    ".jpeg",
    ".pdf"
)

test_files = [
    os.path.join(test_dir, file_name)
    for file_name in os.listdir(test_dir)
    if file_name.lower().endswith(
        supported_extensions
    )
]

if not test_files:
    raise FileNotFoundError(
        f"No test images found in: {test_dir}"
    )

# OCR
ocr_service = OCRService()

# Annotation
annotation_engine = AnnotationEngine()

pdf_processor = PDFProcessor()

annotated_paths = []

for test_file in test_files:

    image_path = test_file

    if test_file.lower().endswith(".pdf"):

        image_path = pdf_processor.convert_pdf_to_image(
            test_file
        )

    # Load image
    image = cv2.imread(image_path)

    if image is None:
        raise FileNotFoundError(
            f"Image not found at: {image_path}"
        )

    height, width = image.shape[:2]

    ocr_results = ocr_service.process_image(
        image_path
    )

    # Validation
    validator = LayoutValidator(
        image_width=width,
        image_height=height
    )

    validation_results = validator.validate_layout(
        ocr_results
    )

    # Badge zone
    badge_zone = (
        0,
        int(height * 0.88),
        width,
        height
    )

    annotated_path = annotation_engine.annotate(
        image_path=image_path,
        ocr_results=ocr_results,
        validation_issues=validation_results["issues"],
        badge_zone=badge_zone
    )

    annotated_paths.append(
        annotated_path
    )

print("\nANNOTATED IMAGES SAVED:\n")

for annotated_path in annotated_paths:
    print(annotated_path)
