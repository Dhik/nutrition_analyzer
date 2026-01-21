# DiabetCare - AI-Powered Nutrition Analyzer

A Django REST API backend that helps diabetic patients make safer food choices using AI-powered nutrition analysis, personalized recipe generation, and an intelligent health chatbot.

## Features

### 1. Food Label Scanning & Analysis
- Upload food package images
- OCR text extraction using Tesseract
- AI-powered diabetes-focused nutrition analysis
- Glycemic index estimation
- Diabetes safety score (1-10)
- Personalized recommendations based on user health profile

### 2. Recipe Generation
- Budget-aware diabetes-friendly recipes
- Considers available ingredients
- Nutritional breakdown per serving
- Glycemic index classification
- Step-by-step cooking instructions

### 3. Dr. DiabetCare Chatbot
- AI-powered diabetes expert assistant
- Evidence-based health guidance
- Context-aware responses with conversation history
- Personalized advice based on user health data

### 4. Health Tracking
- Blood sugar logging
- Weight and activity tracking
- Dashboard with statistics and trends

## Tech Stack

| Component | Technology |
|-----------|------------|
| Framework | Django REST Framework |
| AI/LLM | OpenAI GPT-3.5-turbo |
| OCR | Tesseract |
| Database | SQLite |
| Image Processing | PIL/Pillow |
| Authentication | Token-based (DRF) |

## Installation

### Prerequisites
- Python 3.11+
- Tesseract OCR installed ([Download](https://github.com/tesseract-ocr/tesseract))
- OpenAI API key

### Setup

1. Clone the repository
```bash
git clone https://github.com/yourusername/nutrition-analyzer.git
cd nutrition-analyzer/backend
```

2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Create `.env` file
```env
OPENAI_API_KEY=your_openai_api_key_here
SECRET_KEY=your_django_secret_key
DEBUG=True
```

5. Run migrations
```bash
python manage.py migrate
```

6. Start server
```bash
python manage.py runserver
```

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register/` | User registration |
| POST | `/api/auth/login/` | Login (returns token) |
| POST | `/api/auth/logout/` | Logout |

### Nutrition Analysis
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/analyze/` | Upload image for analysis |
| GET | `/api/analyze/history/` | Get analysis history |

### Recipe Generation
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/recipe/generate/` | Generate diabetes-friendly recipe |
| GET | `/api/recipe/list/` | Get saved recipes |
| DELETE | `/api/recipe/delete/<id>/` | Delete recipe |

### Chatbot
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chat/` | Send message to chatbot |
| GET | `/api/chat/history/` | Get conversation history |

### Profile & Dashboard
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET/POST | `/api/profile/` | Get/update user profile |
| GET | `/api/dashboard/` | Dashboard with stats |
| GET | `/api/statistics/` | Detailed statistics |

### Health Tracking
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/health/log/` | Log health metrics |
| GET | `/api/health/history/` | Get health log history |

## Project Structure

```
backend/
├── analyzer/
│   ├── ai_service.py      # AI/LLM functions (GPT-3.5)
│   ├── ocr_service.py     # Tesseract OCR integration
│   ├── views.py           # API endpoints
│   ├── models.py          # Database models
│   ├── serializers.py     # DRF serializers
│   └── urls.py            # URL routing
├── nutrition_backend/
│   ├── settings.py        # Django settings
│   └── urls.py            # Main URL config
├── media/                 # Uploaded images
├── manage.py
└── requirements.txt
```

## Key AI Functions

### `analyze_food_for_diabetes()`
Analyzes food labels for diabetes safety with personalized recommendations.

### `generate_diabetes_recipe()`
Creates budget-aware, diabetes-friendly recipes with nutritional info.

### `diabetes_chatbot_response()`
Multi-turn chatbot with medical safety guardrails.

## Environment Variables

| Variable | Description |
|----------|-------------|
| `OPENAI_API_KEY` | OpenAI API key for GPT-3.5-turbo |
| `SECRET_KEY` | Django secret key |
| `DEBUG` | Debug mode (True/False) |

## License

This project is for educational and portfolio demonstration purposes.

## Author

Built as a personal project to demonstrate AI/LLM integration with healthcare applications.
