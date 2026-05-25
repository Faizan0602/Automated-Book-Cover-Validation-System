import os
import shutil
import logging

from fastapi import (
    FastAPI,
    File,
    UploadFile,
    HTTPException
)

from fastapi.responses import JSONResponse

from app.core.pipeline import ValidationPipeline


# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# FastAPI app
app = FastAPI(
    title="Automated Book Cover Validation System",
    description=(
        "AI-powered book cover validation "
        "using OCR and layout analysis."
    ),
    version="1.0.0"
)


# Upload directory
UPLOAD_DIR = "uploads"

os.makedirs(
    UPLOAD_DIR,
    exist_ok=True
)


# Allowed file formats
ALLOWED_EXTENSIONS = {
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg"
}


# Initialize unified pipeline
validation_pipeline = ValidationPipeline()


@app.get("/health")
async def health_check():

    """
    Health check endpoint
    """

    return {
        "status": "ok",
        "service": (
            "Book Cover Validation API"
        )
    }


@app.post("/upload")
async def upload_cover(
    file: UploadFile = File(...)
):

    """
    Upload and validate book cover
    """

    try:

        # Validate filename
        if not file.filename:

            raise HTTPException(
                status_code=400,
                detail="No file uploaded."
            )

        # Validate extension
        extension = os.path.splitext(
            file.filename
        )[1].lower()

        if extension not in ALLOWED_EXTENSIONS:

            raise HTTPException(
                status_code=400,
                detail=(
                    f"Unsupported file type: "
                    f"{extension}"
                )
            )

        # Save uploaded file
        file_path = os.path.join(
            UPLOAD_DIR,
            file.filename
        )

        logger.info(
            f"Saving uploaded file: "
            f"{file.filename}"
        )

        with open(file_path, "wb") as buffer:

            shutil.copyfileobj(
                file.file,
                buffer
            )

        logger.info(
            "Running validation pipeline..."
        )

        # Process pipeline
        results = (
            validation_pipeline.process_file(
                file_path
            )
        )

        return JSONResponse(
            status_code=200,
            content=results
        )

    except HTTPException:

        raise

    except Exception as e:

        logger.error(
            f"Upload Processing Error: {e}",
            exc_info=True
        )

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )