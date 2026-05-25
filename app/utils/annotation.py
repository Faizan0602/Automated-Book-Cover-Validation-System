import cv2
import os
import logging
import numpy as np

from typing import List, Dict, Any, Tuple, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AnnotationEngine:

    def __init__(
        self,
        output_dir: str = "outputs/"
    ):

        self.output_dir = output_dir

        if not os.path.exists(self.output_dir):
            os.makedirs(
                self.output_dir,
                exist_ok=True
            )

    def draw_badge_zone(
        self,
        img: np.ndarray,
        badge_bbox: Tuple[int, int, int, int]
    ):

        x1, y1, x2, y2 = badge_bbox

        # Blue reserved zone
        cv2.rectangle(
            img,
            (x1, y1),
            (x2, y2),
            (255, 0, 0),
            2
        )

        cv2.putText(
            img,
            "Reserved Badge Zone",
            (x1 + 10, max(y1 - 10, 25)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 0, 0),
            2
        )

        return img

    def draw_issue_box(
        self,
        img: np.ndarray,
        bbox,
        label,
        offset_index=0
    ):

        x_coords = [int(pt[0]) for pt in bbox]
        y_coords = [int(pt[1]) for pt in bbox]

        x_min = min(x_coords)
        y_min = min(y_coords)

        x_max = max(x_coords)
        y_max = max(y_coords)

        # Red rectangle
        cv2.rectangle(
            img,
            (x_min, y_min),
            (x_max, y_max),
            (0, 0, 255),
            2
        )

        # Better readable labels
        readable_label = (
            label.replace("_", " ")
            .upper()
        )

        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.5
        thickness = 2

        # Text size
        (text_w, text_h), _ = cv2.getTextSize(
            readable_label,
            font,
            font_scale,
            thickness
        )

        # Dynamic vertical offset
        label_y = max(
            y_min - 15 - (offset_index * 28),
            25
        )

        # White background
        cv2.rectangle(
            img,
            (x_min, label_y - text_h - 8),
            (x_min + text_w + 10, label_y + 5),
            (255, 255, 255),
            -1
        )

        # Red label
        cv2.putText(
            img,
            readable_label,
            (x_min + 5, label_y),
            font,
            font_scale,
            (0, 0, 255),
            thickness
        )

        return img

    def annotate(
        self,
        image_path: str,
        ocr_results: List[Dict[str, Any]],
        validation_issues: List[Dict[str, Any]],
        badge_zone: Optional[
            Tuple[int, int, int, int]
        ] = None
    ):

        try:

            # Load image
            img = cv2.imread(image_path)

            if img is None:
                raise FileNotFoundError(
                    f"Image not found: {image_path}"
                )

            # Draw badge zone
            if badge_zone:

                img = self.draw_badge_zone(
                    img,
                    badge_zone
                )

            # Draw issues
            for idx, issue in enumerate(validation_issues):

                bbox = issue.get("bbox")

                label = issue.get(
                    "type",
                    "Issue"
                )

                if bbox:

                    img = self.draw_issue_box(
                        img,
                        bbox,
                        label,
                        offset_index=idx
                    )

            # Output filename
            base_name = os.path.basename(
                image_path
            )

            file_name, ext = os.path.splitext(
                base_name
            )

            output_filename = (
                f"{file_name}_annotated{ext}"
            )

            output_path = os.path.join(
                self.output_dir,
                output_filename
            )

            # Save annotated image
            cv2.imwrite(
                output_path,
                img
            )

            logger.info(
                f"Annotated image saved: "
                f"{output_path}"
            )

            return output_path

        except Exception as e:

            logger.error(
                f"Annotation Error: {e}"
            )

            raise