import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

from app.core.pipeline import ValidationPipeline


# Test file
file_path = "test_images/sample.pdf"  

# Initialize pipeline
pipeline = ValidationPipeline()

# Run pipeline
results = pipeline.process_cover(
    file_path
)

print("\nPIPELINE RESULTS:\n")

print(results)