
# URL Shortener

A full-stack URL shortening application built with Python, Flask,
SQLite, and vanilla JavaScript. Create shareable short links,
redirect users, and track click statistics.

## Features

- Unique Base62 short code generation
- URL validation
- HTTP redirection
- Click tracking
- Persistent SQLite storage
- REST API
- Responsive frontend
- Copy-to-clipboard functionality
- URL deletion
- Automated unit and integration tests

## Technology Stack

- Python
- Flask
- SQLite
- HTML, CSS, JavaScript
- unittest
- Coverage.py

## Installation

```bash
git clone https://github.com/eabay95/url-shortener.git
cd url-shortener

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
python3 app.py
```

Visit http://127.0.0.1:5000 in your browser.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Homepage |
| GET | /health | Health check |
| POST | /api/urls | Create shortened URL |
| GET | /api/urls | List all URLs |
| GET | /api/urls/:code | Retrieve URL details |
| DELETE | /api/urls/:code | Delete URL |
| GET | /:code | Redirect to original URL |

## Example API Request

```bash
curl -X POST http://127.0.0.1:5000/api/urls \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}'
```

## Project Structure

```text
url-shortener/
├── app.py
├── database.py
├── shortener.py
├── requirements.txt
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── app.js
├── tests/
│   ├── __init__.py
│   ├── test_shortener.py
│   ├── test_database.py
│   └── test_app.py
├── README.md
└── .gitignore
```

## Testing

```bash
python3 -m unittest discover -s tests -v
```

## Code Coverage

```bash
coverage run --source=app,database,shortener \
  -m unittest discover -s tests -v

coverage report -m
```

## Future Improvements

- User authentication
- Custom short codes
- Link expiration
- Rate limiting
- QR code generation
- Advanced analytics
- Docker containerization
- Redis caching

## Limitations

This application is designed for local development and learning.
Authentication, abuse prevention, and production deployment
configuration are not implemented.

## Author

Elias Abay
