Automated Book Cover Validation System
Overview
The Automated Book Cover Validation System is an AI-powered publishing QA automation workflow developed for BookLeaf Publishing.
The system automatically monitors uploaded book covers, validates layout quality using OCR and computer vision techniques, detects badge overlap conflicts, generates annotated outputs, logs validation results to Airtable, and sends automated email notifications to authors.
The primary goal of the system is to reduce manual review effort by automating critical layout validation checks while maintaining high detection reliability.
________________________________________
Key Features
AI-Powered OCR Validation
•	OCR-based text extraction using EasyOCR
•	Bounding box analysis for layout validation
•	Dynamic badge overlap detection
•	Safe margin validation
•	Border spacing checks
•	Confidence scoring system
Automated Workflow Pipeline
•	Google Drive folder monitoring
•	Automatic PDF and image processing
•	Real-time validation upon upload
•	Airtable database integration
•	Automated email notifications
•	Annotated image generation
File Support
•	PDF
•	PNG
•	JPG / JPEG
________________________________________
System Architecture
Google Drive Upload
        ↓
Drive Monitor Service
        ↓
FastAPI Validation Pipeline
        ↓
PDF Processor
        ↓
OCR Engine (EasyOCR)
        ↓
Layout Validator
        ↓
Annotation Engine
        ↓
Airtable Logging
        ↓
Email Notification System
________________________________________
Workflow Automation
Processing Flow
1.	User uploads book cover to monitored Google Drive folder
2.	Drive monitor automatically detects new file
3.	File is downloaded locally
4.	Validation pipeline starts automatically
5.	OCR extracts text and bounding boxes
6.	Layout validator checks:
o	badge overlap conflicts
o	safe margin violations
o	border spacing issues
7.	Annotation engine generates visual output
8.	Airtable record is automatically updated
9.	Email notification is sent to author
________________________________________
Validation Rules
Critical Detection Capabilities
•	Text overlap with award badge area
•	Author name positioning conflicts
•	Footer safe-zone violations
•	Text-to-border spacing violations
Safe Area Rules
•	Front cover dimensions: 5x8 inches
•	3mm safe margins on each side
•	Bottom 9mm reserved for award emblem
Status Classification
PASS
•	All validation rules satisfied
•	No critical issues detected
REVIEW NEEDED
•	Potential overlap detected
•	Borderline spacing issues
•	Low confidence validation cases
________________________________________
Tech Stack
Backend
•	Python
•	FastAPI
Computer Vision & OCR
•	OpenCV
•	EasyOCR
Automation & Integrations
•	Google Drive API
•	Airtable API
•	SMTP Email Automation
Utilities
•	PDF Processing
•	Logging
•	File Monitoring
________________________________________
Project Structure
book-cover-validation-system/
│
├── app/
│   ├── core/
│   ├── integrations/
│   ├── services/
│   ├── utils/
│   └── validators/
│
├── outputs/
├── uploads/
├── tests/
├── drive_monitor.py
├── requirements.txt
├── README.md
└── credentials.json
________________________________________
Installation
Clone Repository
git clone <your-github-repo-url>
cd book-cover-validation-system
Create Virtual Environment
python -m venv venv
Activate Virtual Environment
Windows
venv\Scripts\activate
Mac/Linux
source venv/bin/activate
Install Dependencies
pip install -r requirements.txt
________________________________________
Google Drive Setup
1.	Enable Google Drive API
2.	Create OAuth credentials
3.	Download credentials.json
4.	Place credentials.json in project root
5.	Create monitored Google Drive folder
6.	Add folder ID inside drive_monitor.py
________________________________________
Running the System
Start FastAPI Server
uvicorn app.main:app --reload
Start Google Drive Monitoring
python drive_monitor.py
________________________________________
API Endpoint
Upload Cover
POST /upload
Supports:
•	PDF
•	PNG
•	JPG
•	JPEG
________________________________________
Example Output
{
  "status": "PASS",
  "confidence_score": 98,
  "issues": [],
  "annotated_image": "outputs/sample_page_1_annotated.png",
  "ocr_text_count": 31
}
________________________________________
Airtable Integration
The system automatically creates Airtable records containing:
•	filename
•	validation status
•	confidence score
•	OCR text count
•	issue details
•	annotated output path
•	timestamps
________________________________________
Email Notification System
Automated emails include:
•	Personalized greeting
•	Validation status
•	Confidence score
•	Detected issues
•	Correction instructions
•	Resubmission guidance
________________________________________
Accuracy & Performance
Detection Reliability
•	~90–95% reliability for critical badge overlap detection
•	Real-time automated processing
•	Designed to reduce manual review workload significantly
Scalability
•	Supports automated monthly batch processing
•	Handles PDF and image workflows
•	Extensible validation architecture
________________________________________
Sample Outputs
PASS Workflow
•	Google Drive upload
•	Automatic processing
•	Airtable updated
•	PASS email generated
REVIEW NEEDED Workflow
•	Badge overlap detected
•	Annotated image generated
•	Airtable updated
•	Detailed correction email generated
________________________________________
Future Improvements
•	Deep learning-based layout classification
•	Advanced typography analysis
•	Frontend dashboard
•	Docker deployment
•	Cloud deployment pipeline
•	Real-time webhook triggers
________________________________________
Author
Faizan Ahmad
________________________________________
License
This project was developed as part of a technical assessment for AI Automation Workflow Engineering.
