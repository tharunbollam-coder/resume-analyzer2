# Smart Resume Analyzer

A full-stack web application that uses AI to analyze resumes and provide intelligent feedback and suggestions for improvement.

## Features

- **PDF Resume Upload**: Upload PDF resumes for analysis
- **AI-Powered Analysis**: Uses Google's Gemini AI to extract structured data and provide feedback
- **Resume Rating**: Get a numerical rating (1-10) for your resume
- **Skill Extraction**: Automatically identifies core and soft skills
- **Improvement Suggestions**: Receive actionable advice to enhance your resume
- **Upskill Recommendations**: Get suggestions for skills to learn based on current market trends
- **History Tracking**: View all previously analyzed resumes
- **Modern UI**: Clean, responsive interface built with React and Tailwind CSS

## Tech Stack

### Backend
- **FastAPI**: Modern Python web framework
- **SQLite**: Lightweight database for storing resume data
- **Google Generative AI**: Gemini AI for resume analysis
- **PDFPlumber**: PDF text extraction
- **Uvicorn**: ASGI server

### Frontend
- **React**: Modern JavaScript library for building user interfaces
- **Vite**: Fast build tool and development server
- **Tailwind CSS**: Utility-first CSS framework
- **Lucide React**: Beautiful icon library

## Prerequisites

- Python 3.8 or higher
- Node.js 16 or higher
- npm or yarn
- Google Gemini API key (optional - app works with mock data without it)

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd resume-analyzer2
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env
```

Edit the `.env` file and add your Gemini API key:
```
GEMINI_API_KEY=your_actual_api_key_here
```

### 3. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install
```

## Running the Application

### Start the Backend Server

```bash
cd backend
python main.py
```

The backend will be available at `http://localhost:8000`

### Start the Frontend Development Server

```bash
cd frontend
npm run dev
```

The frontend will be available at `http://localhost:5173`

## API Endpoints

- `GET /` - Health check
- `POST /api/upload` - Upload and analyze a resume
- `GET /api/resumes` - Get list of all analyzed resumes
- `GET /api/resumes/{resume_id}` - Get detailed analysis for a specific resume

## Usage

1. **Upload Resume**: Navigate to the upload tab and select a PDF resume file
2. **View Analysis**: After upload, view the comprehensive analysis including:
   - Personal information extraction
   - Resume rating (1-10)
   - Core and soft skills identification
   - Areas for improvement
   - Recommended skills to learn
3. **Browse History**: Use the history tab to view all previously analyzed resumes
4. **View Details**: Click on any resume in the history to see its full analysis

## Configuration

### Environment Variables

- `GEMINI_API_KEY`: Your Google Gemini API key (optional)

### Getting a Gemini API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add it to your `.env` file

**Note**: The application will work without an API key using mock data for testing purposes.

## Development

### Backend Development

```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Development

```bash
cd frontend
npm run dev
```

### Building for Production

```bash
cd frontend
npm run build
```

## Database

The application uses SQLite with the following schema:

```sql
CREATE TABLE resumes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    uploaded_at DATETIME NOT NULL,
    name TEXT,
    email TEXT,
    phone TEXT,
    extracted_data TEXT,
    llm_analysis TEXT
);
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

If you encounter any issues or have questions, please create an issue in the repository.
