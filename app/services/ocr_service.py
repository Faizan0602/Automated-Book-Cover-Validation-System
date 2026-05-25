import easyocr
import cv2
import numpy as np
import logging
from typing import List, Dict, Any, Union

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OCRService:
    """
    OCR Service using EasyOCR
    """

    def __init__(self, languages: List[str] = ['en'], use_gpu: bool = False):
        try:
            logger.info("Initializing EasyOCR...")
            self.reader = easyocr.Reader(languages, gpu=use_gpu)
            logger.info("EasyOCR initialized successfully.")

        except Exception as e:
            logger.error(f"OCR Initialization Failed: {e}")
            raise RuntimeError(f"OCR Initialization Failed: {e}")

    def load_image(self, image_input: Union[str, np.ndarray, bytes]):

        try:
            if isinstance(image_input, str):

                img = cv2.imread(image_input)

                if img is None:
                    raise FileNotFoundError(
                        f"Image not found: {image_input}"
                    )

                return img

            elif isinstance(image_input, bytes):

                nparr = np.frombuffer(image_input, np.uint8)

                img = cv2.imdecode(
                    nparr,
                    cv2.IMREAD_COLOR
                )

                return img

            elif isinstance(image_input, np.ndarray):

                return image_input

            else:
                raise TypeError(
                    f"Unsupported image type: {type(image_input)}"
                )

        except Exception as e:
            logger.error(f"Image Loading Error: {e}")
            raise

    def process_image(
        self,
        image_input: Union[str, np.ndarray, bytes],
        min_confidence: float = 0.30
    ) -> List[Dict[str, Any]]:

        try:
            img = self.load_image(image_input)

            results = self.reader.readtext(
                img,
                detail=1
            )

            structured_output = []

            for (bbox, text, prob) in results:

                # Skip weak detections
                if prob < min_confidence:
                    continue

                formatted_bbox = [
                    [int(pt[0]), int(pt[1])]
                    for pt in bbox
                ]

                structured_output.append({
                    "text": text,
                    "confidence": round(float(prob), 2),
                    "bbox": formatted_bbox
                })

            logger.info(
                f"OCR extraction completed. "
                f"Detected {len(structured_output)} text regions."
            )

            return structured_output

        except Exception as e:
            logger.error(f"OCR Processing Error: {e}")
            raise