Language Translator
A Flask-based web application that translates English text into multiple languages using Hugging Face's transformers library. The app features a user-friendly interface built with HTML, Tailwind CSS, and JavaScript, and supports languages such as Spanish, French, German, and more.
Features

Translate English text into 13 supported languages.
Language detection to ensure input text is in English.
Responsive and accessible UI with Tailwind CSS.
Error handling for invalid inputs, unsupported languages, and API failures.
Model caching with LRU eviction to optimize performance.
Logging for debugging and monitoring errors.

Project Structure
language-translator/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── static/                 # Static assets
│   ├── css/
│   │   └── styles.css      # Custom CSS styles
│   ├── js/
│   │   └── script.js       # JavaScript for frontend logic
│   └── favicon.ico         # Favicon (optional)
├── templates/
│   └── index.html          # HTML template for the frontend
└── README.md               # Project documentation

Supported Languages

Spanish
French
Italian
Portuguese
German
Russian
Japanese
Chinese (Simplified)
Arabic
Hindi

Prerequisites

Python 3.8 or higher
Virtual environment (recommended)
Internet connection (for downloading Hugging Face models)

Setup Instructions

Clone the Repository (if applicable):
git clone <repository-url>
cd language-translator


Set Up a Virtual Environment:
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate


Install Dependencies:
pip install -r requirements.txt


Run the Application:
python app.py


Access the App:Open your browser and navigate to http://localhost:5000.


Usage

Enter English text in the "Input Text" textarea.
Select a target language from the dropdown (e.g., Spanish, French).
Click the "Translate" button or press Enter to see the translated text.
View the result in the "Translated Text" textarea. Errors (e.g., non-English input, unsupported language) will be displayed above the translated text.

Development Notes

CORS: The app allows requests from http://localhost:5000 for development. Update the CORS origin in app.py for production.
Favicon: The app serves a favicon.ico from the static folder. If you don’t need a favicon, remove the /favicon.ico route in app.py and the <link> tag in index.html.
Model Caching: The app caches up to 5 translation models to optimize memory usage. Adjust MAX_CACHED_MODELS in app.py as needed.
Production: Use a production server like Gunicorn for deployment:gunicorn -w 4 -b 0.0.0.0:5000 app:app



Troubleshooting

Missing favicon.ico: If you see a "Favicon not found" error, either add a favicon.ico file to the static folder or remove the favicon-related code.
Model Loading Errors: Ensure you have an internet connection for downloading models. Check logs for specific errors.
CORS Issues: If API requests fail due to CORS, update the origins in app.py to match your frontend domain.

Dependencies
See requirements.txt for the full list. Key dependencies include:

Flask: Web framework
Flask-CORS: Cross-Origin Resource Sharing
transformers: Hugging Face library for translation models
torch: Backend for transformers
langdetect: Language detection

Contributing
Feel free to fork the repository, make improvements, and submit pull requests. Issues and feature requests are welcome!
License
This project is licensed under the MIT License.
