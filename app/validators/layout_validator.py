import logging

from typing import (
    Any,
    Dict,
    List,
    Optional,
    Tuple
)


logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


class LayoutValidator:

    """
    Layout validation engine for book-cover OCR results.

    The validator intentionally avoids cover-specific text rules. It uses
    geometry, OCR confidence, text-box size, and relative positioning to catch
    conflicts in the reserved front-cover footer/emblem area.
    """

    FOOTER_ZONE_START_RATIO = 0.88
    FOOTER_ZONE_END_RATIO = 0.995

    BADGE_OVERLAP_RATIO = 0.22
    BADGE_OVERLAP_RATIO_LOW_CONF = 0.45

    TEXT_OVERLAP_RATIO = 0.20
    TEXT_OVERLAP_RATIO_LOW_CONF = 0.35

    MIN_BORDER_TEXT_AREA_RATIO = 0.006

    def __init__(
        self,
        image_width: int,
        image_height: int,
        badge_zone: Optional[
            Tuple[int, int, int, int]
        ] = None
    ):

        self.image_width = image_width
        self.image_height = image_height
        self.base_badge_zone = badge_zone

    # ====================================
    # Rectangle Utilities
    # ====================================

    def _rectangles_overlap(
        self,
        rect1,
        rect2
    ) -> bool:

        x1_min, y1_min, x1_max, y1_max = rect1
        x2_min, y2_min, x2_max, y2_max = rect2

        return (
            x1_min < x2_max and
            x1_max > x2_min and
            y1_min < y2_max and
            y1_max > y2_min
        )

    def _rectangle_area(
        self,
        rect
    ) -> float:

        x_min, y_min, x_max, y_max = rect

        return float(
            max(0, x_max - x_min) *
            max(0, y_max - y_min)
        )

    def _intersection_area(
        self,
        rect1,
        rect2
    ) -> float:

        x1_min, y1_min, x1_max, y1_max = rect1
        x2_min, y2_min, x2_max, y2_max = rect2

        overlap_width = max(
            0,
            min(x1_max, x2_max) -
            max(x1_min, x2_min)
        )

        overlap_height = max(
            0,
            min(y1_max, y2_max) -
            max(y1_min, y2_min)
        )

        return float(
            overlap_width * overlap_height
        )

    def _center(
        self,
        rect
    ) -> Tuple[float, float]:

        x_min, y_min, x_max, y_max = rect

        return (
            (x_min + x_max) / 2,
            (y_min + y_max) / 2
        )

    def _overlap_ratio(
        self,
        rect,
        zone
    ) -> float:

        rect_area = self._rectangle_area(
            rect
        )

        if rect_area <= 0:

            return 0.0

        return (
            self._intersection_area(
                rect,
                zone
            ) / rect_area
        )

    def _extract_region(
        self,
        result: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:

        bbox = result.get("bbox")

        if not bbox:

            return None

        x_coords = [
            pt[0] for pt in bbox
        ]

        y_coords = [
            pt[1] for pt in bbox
        ]

        rect = (
            min(x_coords),
            min(y_coords),
            max(x_coords),
            max(y_coords)
        )

        text = result.get(
            "text",
            ""
        )

        return {
            "bbox":
                bbox,
            "text":
                text,
            "confidence":
                float(
                    result.get(
                        "confidence",
                        1.0
                    )
                ),
            "rect":
                rect
        }

    # ====================================
    # Cover / Zone Geometry
    # ====================================

    def _estimate_front_cover_bounds(
        self,
        regions: List[Dict[str, Any]]
    ) -> Tuple[int, int, int, int]:

        """
        Estimate the front-cover working area from OCR distribution.

        Most wraparound covers have back cover on the left and front cover on
        the right. Single front-cover files use the whole image width.
        """

        if not regions:

            return (
                0,
                0,
                self.image_width,
                self.image_height
            )

        left_regions = 0
        right_regions = 0

        for region in regions:

            x_center, _ = self._center(
                region["rect"]
            )

            if x_center < self.image_width * 0.45:

                left_regions += 1

            elif x_center > self.image_width * 0.55:

                right_regions += 1

        is_spread = (
            left_regions >= 4 and
            right_regions >= 3
        )

        front_x_min = (
            int(self.image_width * 0.50)
            if is_spread else
            0
        )

        front_x_max = self.image_width

        front_regions = [
            region for region in regions
            if self._center(region["rect"])[0] >= front_x_min
        ]

        if not front_regions:

            return (
                front_x_min,
                0,
                front_x_max,
                self.image_height
            )

        text_y_min = min(
            region["rect"][1]
            for region in regions
        )

        text_y_max = max(
            region["rect"][3]
            for region in regions
        )

        text_height = max(
            1,
            text_y_max - text_y_min
        )

        has_large_page_margin = (
            text_height < self.image_height * 0.70 or
            text_y_max < self.image_height * 0.90
        )

        if has_large_page_margin:

            y_padding = max(
                10,
                int(text_height * 0.05)
            )

            cover_y_min = max(
                0,
                text_y_min - y_padding
            )

            cover_y_max = min(
                self.image_height,
                text_y_max + y_padding
            )

        else:

            cover_y_min = 0
            cover_y_max = self.image_height

        return (
            front_x_min,
            cover_y_min,
            front_x_max,
            cover_y_max
        )

    def _calculate_dynamic_badge_zone(
        self,
        cover_bounds: Optional[
            Tuple[int, int, int, int]
        ] = None
    ) -> Tuple[int, int, int, int]:

        """
        Calculate the generic reserved front-footer/emblem zone.

        The assignment reserves the lower front-cover footer for the award
        emblem. In practice, a small clearance band above the physical 9mm
        strip is needed because OCR boxes include glyph height and rendering
        bleed.
        """

        if self.base_badge_zone:

            (
                base_x_min,
                base_y_min,
                base_x_max,
                base_y_max
            ) = self.base_badge_zone

            margin_x = int(
                self.image_width * 0.005
            )

            margin_y = int(
                self.image_height * 0.005
            )

            return (
                max(0, base_x_min - margin_x),
                max(0, base_y_min - margin_y),
                min(self.image_width, base_x_max + margin_x),
                min(self.image_height, base_y_max + margin_y)
            )

        if not cover_bounds:

            cover_bounds = (
                0,
                0,
                self.image_width,
                self.image_height
            )

        (
            front_x_min,
            cover_y_min,
            front_x_max,
            cover_y_max
        ) = cover_bounds

        front_width = max(
            1,
            front_x_max - front_x_min
        )

        cover_height = max(
            1,
            cover_y_max - cover_y_min
        )

        x_padding = int(
            front_width * 0.02
        )

        y_min = (
            cover_y_min +
            int(
                cover_height *
                self.FOOTER_ZONE_START_RATIO
            )
        )

        y_max = (
            cover_y_min +
            int(
                cover_height *
                self.FOOTER_ZONE_END_RATIO
            )
        )

        return (
            max(0, front_x_min + x_padding),
            max(0, y_min),
            min(self.image_width, front_x_max - x_padding),
            min(self.image_height, y_max)
        )

    # ====================================
    # Text Classification
    # ====================================

    def _is_barcode_or_isbn_text(
        self,
        text: str
    ) -> bool:

        alnum = [
            char for char in text
            if char.isalnum()
        ]

        digits = [
            char for char in text
            if char.isdigit()
        ]

        if not alnum:

            return False

        digit_ratio = (
            len(digits) / len(alnum)
        )

        return (
            len(digits) >= 10 and
            digit_ratio >= 0.75
        )

    def _is_compact_footer_candidate(
        self,
        region: Dict[str, Any],
        cover_bounds: Tuple[int, int, int, int],
        badge_zone: Tuple[int, int, int, int]
    ) -> bool:

        rect = region["rect"]

        if self._overlap_ratio(
            rect,
            badge_zone
        ) <= 0:

            return False

        text = region["text"].strip()

        if len(text) < 2:

            return False

        (
            front_x_min,
            cover_y_min,
            front_x_max,
            cover_y_max
        ) = cover_bounds

        cover_height = max(
            1,
            cover_y_max - cover_y_min
        )

        front_width = max(
            1,
            front_x_max - front_x_min
        )

        x_min, y_min, x_max, y_max = rect

        box_width = max(
            0,
            x_max - x_min
        )

        box_height = max(
            0,
            y_max - y_min
        )

        x_center, _ = self._center(
            rect
        )

        return (
            box_height <= cover_height * 0.035 and
            box_width <= front_width * 0.75 and
            x_center >= front_x_min and
            x_center <= front_x_max
        )

    def _has_footer_group(
        self,
        region: Dict[str, Any],
        candidates: List[Dict[str, Any]],
        cover_bounds: Tuple[int, int, int, int]
    ) -> bool:

        (
            front_x_min,
            cover_y_min,
            front_x_max,
            cover_y_max
        ) = cover_bounds

        front_width = max(
            1,
            front_x_max - front_x_min
        )

        cover_height = max(
            1,
            cover_y_max - cover_y_min
        )

        rect = region["rect"]

        width = max(
            0,
            rect[2] - rect[0]
        )

        if width >= front_width * 0.35:

            return True

        x_center, y_center = self._center(
            rect
        )

        for candidate in candidates:

            if candidate is region:

                continue

            other_x, other_y = self._center(
                candidate["rect"]
            )

            if (
                abs(other_x - x_center) <= front_width * 0.28 and
                abs(other_y - y_center) <= cover_height * 0.08
            ):

                return True

        return False

    def _is_allowed_footer_region(
        self,
        region: Dict[str, Any],
        compact_footer_candidates: List[Dict[str, Any]],
        cover_bounds: Tuple[int, int, int, int]
    ) -> bool:

        if self._is_barcode_or_isbn_text(
            region["text"]
        ):

            return True

        if region not in compact_footer_candidates:

            return False

        return self._has_footer_group(
            region,
            compact_footer_candidates,
            cover_bounds
        )

    def _front_footer_overlap_threshold(
        self,
        region: Dict[str, Any]
    ) -> float:

        if region["confidence"] < 0.45:

            return self.BADGE_OVERLAP_RATIO_LOW_CONF

        return self.BADGE_OVERLAP_RATIO

    # ====================================
    # Detection Rules
    # ====================================

    def _check_badge_overlap(
        self,
        region: Dict[str, Any],
        badge_zone: Tuple[int, int, int, int],
        compact_footer_candidates: List[Dict[str, Any]],
        cover_bounds: Tuple[int, int, int, int]
    ) -> bool:

        """
        Detect generic content entering the reserved footer/emblem area.
        """

        if self._is_allowed_footer_region(
            region,
            compact_footer_candidates,
            cover_bounds
        ):

            return False

        overlap_ratio = self._overlap_ratio(
            region["rect"],
            badge_zone
        )

        threshold = self._front_footer_overlap_threshold(
            region
        )

        return (
            overlap_ratio >= threshold
        )

    def _check_text_overlap(
        self,
        region: Dict[str, Any],
        other_region: Dict[str, Any],
        badge_zone: Tuple[int, int, int, int]
    ) -> bool:

        """
        Detect OCR boxes physically colliding inside the front-footer zone.
        """

        rect = region["rect"]
        other_rect = other_region["rect"]

        if not (
            self._overlap_ratio(rect, badge_zone) > 0 and
            self._overlap_ratio(other_rect, badge_zone) > 0
        ):

            return False

        if self._is_barcode_or_isbn_text(
            region["text"]
        ) or self._is_barcode_or_isbn_text(
            other_region["text"]
        ):

            return False

        if not self._rectangles_overlap(
            rect,
            other_rect
        ):

            return False

        smaller_area = min(
            self._rectangle_area(rect),
            self._rectangle_area(other_rect)
        )

        if smaller_area <= 0:

            return False

        overlap_ratio = (
            self._intersection_area(
                rect,
                other_rect
            ) / smaller_area
        )

        min_confidence = min(
            region["confidence"],
            other_region["confidence"]
        )

        threshold = (
            self.TEXT_OVERLAP_RATIO_LOW_CONF
            if min_confidence < 0.45 else
            self.TEXT_OVERLAP_RATIO
        )

        return (
            overlap_ratio >= threshold
        )

    def _check_border_spacing(
        self,
        region: Dict[str, Any]
    ) -> bool:

        rect = region["rect"]

        image_area = max(
            1,
            self.image_width * self.image_height
        )

        text_area_ratio = (
            self._rectangle_area(rect) /
            image_area
        )

        if text_area_ratio < self.MIN_BORDER_TEXT_AREA_RATIO:

            return False

        margin_x = int(
            self.image_width * 0.012
        )

        margin_y = int(
            self.image_height * 0.012
        )

        x_min, y_min, x_max, y_max = rect

        return (
            x_min <= margin_x or
            y_min <= margin_y or
            x_max >= self.image_width - margin_x or
            y_max >= self.image_height - margin_y
        )

    def _build_issue(
        self,
        issue_type: str,
        severity: str,
        text: str,
        message: str,
        bbox
    ) -> Dict[str, Any]:

        return {
            "type":
                issue_type,
            "severity":
                severity,
            "text":
                text,
            "message":
                message,
            "bbox":
                bbox
        }

    # ====================================
    # Main Validation
    # ====================================

    def validate_layout(
        self,
        ocr_results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:

        issues = []

        regions = []

        for result in ocr_results:

            try:

                region = self._extract_region(
                    result
                )

                if region:

                    regions.append(
                        region
                    )

            except Exception as e:

                logger.warning(
                    f"Validation skipped: {e}"
                )

        cover_bounds = self._estimate_front_cover_bounds(
            regions
        )

        safe_badge_zone = self._calculate_dynamic_badge_zone(
            cover_bounds
        )

        logger.info(
            f"Estimated front cover bounds: "
            f"{cover_bounds}"
        )

        logger.info(
            f"Safe badge zone: "
            f"{safe_badge_zone}"
        )

        compact_footer_candidates = [
            region for region in regions
            if self._is_compact_footer_candidate(
                region,
                cover_bounds,
                safe_badge_zone
            )
        ]

        issued_bboxes = set()

        for region in regions:

            bbox_key = str(
                region["bbox"]
            )

            if self._check_badge_overlap(
                region,
                safe_badge_zone,
                compact_footer_candidates,
                cover_bounds
            ):

                issues.append(
                    self._build_issue(
                        "badge_overlap",
                        "high",
                        region["text"],
                        (
                            f"'{region['text']}' enters the "
                            f"reserved front-cover footer zone"
                        ),
                        region["bbox"]
                    )
                )

                issued_bboxes.add(
                    bbox_key
                )

            elif self._check_border_spacing(
                region
            ):

                issues.append(
                    self._build_issue(
                        "border_spacing",
                        "medium",
                        region["text"],
                        f"'{region['text']}' too close to border",
                        region["bbox"]
                    )
                )

                issued_bboxes.add(
                    bbox_key
                )

        for idx, region in enumerate(regions):

            if str(region["bbox"]) in issued_bboxes:

                continue

            for other_region in regions[
                idx + 1:
            ]:

                if str(other_region["bbox"]) in issued_bboxes:

                    continue

                if not self._check_text_overlap(
                    region,
                    other_region,
                    safe_badge_zone
                ):

                    continue

                issue_text = (
                    f"{region['text']} / "
                    f"{other_region['text']}"
                )

                issues.append(
                    self._build_issue(
                        "text_overlap",
                        "high",
                        issue_text,
                        (
                            f"'{region['text']}' overlaps "
                            f"'{other_region['text']}' "
                            f"in the reserved footer area"
                        ),
                        region["bbox"]
                    )
                )

                issued_bboxes.add(
                    str(region["bbox"])
                )

                issued_bboxes.add(
                    str(other_region["bbox"])
                )

                break

        review_issues = [
            issue for issue in issues
            if issue["severity"] in [
                "high",
                "medium"
            ]
        ]

        status = (
            "REVIEW NEEDED"
            if review_issues else
            "PASS"
        )

        confidence_score = max(
            50,
            98 - (len(review_issues) * 5)
        )

        return {
            "status":
                status,
            "confidence_score":
                confidence_score,
            "issues":
                issues
        }
