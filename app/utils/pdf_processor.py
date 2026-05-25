import os
import logging

from pdf2image import convert_from_path


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PDFProcessor:

    def __init__(
        self,
        output_dir: str = "uploads/",
        poppler_path: str = r"C:\poppler-26.02.0\Library\bin"
    ):

        self.output_dir = output_dir
        self.poppler_path = poppler_path

        # Create output directory
        if not os.path.exists(self.output_dir):

            os.makedirs(
                self.output_dir,
                exist_ok=True
            )

    def convert_pdf_to_image(
        self,
        pdf_path: str
    ):

        """
        Convert first page of PDF into PNG image.
        """

        try:

            logger.info(
                f"Converting PDF: {pdf_path}"
            )

            # Convert PDF pages
            pages = convert_from_path(
                pdf_path,
                dpi=300,
                first_page=1,
                last_page=1,
                poppler_path=self.poppler_path
            )

            if not pages:
                raise ValueError(
                    "No pages found in PDF."
                )

            first_page = pages[0]

            # Generate output filename
            pdf_name = os.path.splitext(
                os.path.basename(pdf_path)
            )[0]

            output_path = os.path.join(
                self.output_dir,
                f"{pdf_name}_page_1.png"
            )

            # Save image
            first_page.save(
                output_path,
                "PNG"
            )

            logger.info(
                f"PDF converted successfully: "
                f"{output_path}"
            )

            return output_path

        except Exception as e:

            logger.error(
                f"PDF Conversion Error: {e}"
            )

            raise