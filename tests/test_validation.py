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


image_path = "test_images/sample.pdf"

# Load image
image = cv2.imread(image_path)

if image is None:
    raise FileNotFoundError(
        f"Image not found at: {image_path}"
    )

height, width = image.shape[:2]

# OCR
ocr_service = OCRService()

ocr_results = ocr_service.process_image(image_path)

# Validation
validator = LayoutValidator(
    image_width=width,
    image_height=height
)

validation_results = validator.validate_layout(
    ocr_results
)

print("\nVALIDATION RESULTS:\n")
print(validation_results)