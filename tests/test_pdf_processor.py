import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

from app.utils.pdf_processor import PDFProcessor


pdf_path = "test_images/sample.pdf"

processor = PDFProcessor()

output_image = processor.convert_pdf_to_image(
    pdf_path
)

print("\nPDF CONVERTED SUCCESSFULLY:\n")
print(output_image)