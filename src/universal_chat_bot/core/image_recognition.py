"""Image recognition functionality using template matching and OCR."""

import logging
from typing import Optional, Tuple, List
import cv2
import numpy as np

logger = logging.getLogger(__name__)


class ImageRecognizer:
    """Performs image recognition operations on screenshots."""

    def __init__(self):
        """Initialize the ImageRecognizer."""
        self.templates = {}

    def load_template(self, name: str, image_path: str) -> bool:
        """
        Load a template image for matching.

        Args:
            name: Name to identify this template
            image_path: Path to the template image file

        Returns:
            True if loaded successfully, False otherwise
        """
        try:
            template = cv2.imread(image_path)
            if template is None:
                logger.error(f"Failed to load template image: {image_path}")
                return False
            self.templates[name] = template
            logger.info(f"Loaded template '{name}' from {image_path}")
            return True
        except Exception as e:
            logger.error(f"Error loading template: {e}")
            return False

    def find_template(
        self,
        screenshot: np.ndarray,
        template_name: str,
        threshold: float = 0.8,
        method: int = cv2.TM_CCOEFF_NORMED
    ) -> Optional[Tuple[int, int, int, int]]:
        """
        Find a template in the screenshot using template matching.

        Args:
            screenshot: Screenshot to search in (BGR format)
            template_name: Name of the loaded template to search for
            threshold: Matching threshold (0.0 to 1.0)
            method: OpenCV matching method

        Returns:
            Tuple of (x, y, width, height) if found, None otherwise
        """
        if template_name not in self.templates:
            logger.error(f"Template '{template_name}' not loaded")
            return None

        template = self.templates[template_name]
        try:
            result = cv2.matchTemplate(screenshot, template, method)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

            if method in [cv2.TM_SQDIFF, cv2.TM_SQDIFF_NORMED]:
                match_val = min_val
                match_loc = min_loc
                found = match_val < (1.0 - threshold)
            else:
                match_val = max_val
                match_loc = max_loc
                found = match_val >= threshold

            if found:
                h, w = template.shape[:2]
                return (match_loc[0], match_loc[1], w, h)
            else:
                logger.debug(f"Template '{template_name}' not found (match value: {match_val})")
                return None
        except Exception as e:
            logger.error(f"Error in template matching: {e}")
            return None

    def find_all_templates(
        self,
        screenshot: np.ndarray,
        template_name: str,
        threshold: float = 0.8,
        method: int = cv2.TM_CCOEFF_NORMED
    ) -> List[Tuple[int, int, int, int]]:
        """
        Find all occurrences of a template in the screenshot.

        Args:
            screenshot: Screenshot to search in (BGR format)
            template_name: Name of the loaded template to search for
            threshold: Matching threshold (0.0 to 1.0)
            method: OpenCV matching method

        Returns:
            List of tuples (x, y, width, height) for each match
        """
        if template_name not in self.templates:
            logger.error(f"Template '{template_name}' not loaded")
            return []

        template = self.templates[template_name]
        try:
            result = cv2.matchTemplate(screenshot, template, method)
            h, w = template.shape[:2]

            locations = []
            if method in [cv2.TM_SQDIFF, cv2.TM_SQDIFF_NORMED]:
                loc = np.where(result < (1.0 - threshold))
            else:
                loc = np.where(result >= threshold)

            for pt in zip(*loc[::-1]):
                locations.append((pt[0], pt[1], w, h))

            # Remove overlapping detections
            locations = self._non_max_suppression(locations, 0.5)
            return locations
        except Exception as e:
            logger.error(f"Error in template matching: {e}")
            return []

    def _non_max_suppression(
        self,
        boxes: List[Tuple[int, int, int, int]],
        overlap_thresh: float = 0.5
    ) -> List[Tuple[int, int, int, int]]:
        """
        Apply non-maximum suppression to remove overlapping detections.

        Args:
            boxes: List of (x, y, w, h) boxes
            overlap_thresh: Overlap threshold for suppression

        Returns:
            Filtered list of boxes
        """
        if len(boxes) == 0:
            return []

        boxes_array = np.array(boxes)
        x1 = boxes_array[:, 0]
        y1 = boxes_array[:, 1]
        x2 = x1 + boxes_array[:, 2]
        y2 = y1 + boxes_array[:, 3]
        areas = boxes_array[:, 2] * boxes_array[:, 3]

        indices = np.arange(len(boxes))
        selected = []

        while len(indices) > 0:
            i = indices[0]
            selected.append(i)

            xx1 = np.maximum(x1[i], x1[indices[1:]])
            yy1 = np.maximum(y1[i], y1[indices[1:]])
            xx2 = np.minimum(x2[i], x2[indices[1:]])
            yy2 = np.minimum(y2[i], y2[indices[1:]])

            w = np.maximum(0, xx2 - xx1)
            h = np.maximum(0, yy2 - yy1)
            overlap = (w * h) / areas[indices[1:]]

            indices = indices[1:][overlap <= overlap_thresh]

        return [boxes[i] for i in selected]

    def ocr_region(
        self,
        screenshot: np.ndarray,
        x: int,
        y: int,
        width: int,
        height: int,
        lang: str = 'eng+chi_sim'
    ) -> str:
        """
        Perform OCR on a specific region of the screenshot.

        Args:
            screenshot: Screenshot to perform OCR on (BGR format)
            x: Left coordinate of region
            y: Top coordinate of region
            width: Width of region
            height: Height of region
            lang: Language for OCR (default: 'eng+chi_sim' for English and Simplified Chinese)

        Returns:
            Extracted text as string
        """
        try:
            import pytesseract
            region = screenshot[y:y+height, x:x+width]
            # Convert BGR to RGB for pytesseract
            region_rgb = cv2.cvtColor(region, cv2.COLOR_BGR2RGB)
            text = pytesseract.image_to_string(region_rgb, lang=lang)
            return text.strip()
        except ImportError:
            logger.error("pytesseract not available, OCR not supported")
            return ""
        except Exception as e:
            logger.error(f"Error performing OCR: {e}")
            return ""

    def detect_text_regions(self, screenshot: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Detect regions that likely contain text in the screenshot.

        Args:
            screenshot: Screenshot to analyze (BGR format)

        Returns:
            List of tuples (x, y, width, height) for detected text regions
        """
        try:
            gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
            # Apply threshold to get binary image
            _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Find contours
            contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Filter contours by size and aspect ratio
            regions = []
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = w / float(h) if h > 0 else 0
                # Filter by size and aspect ratio typical for text
                if 10 < w < 1000 and 5 < h < 100 and 0.1 < aspect_ratio < 20:
                    regions.append((x, y, w, h))
            
            return regions
        except Exception as e:
            logger.error(f"Error detecting text regions: {e}")
            return []
