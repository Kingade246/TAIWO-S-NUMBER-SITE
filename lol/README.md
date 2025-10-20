# Number Marketplace

A Django app for buying unique numbers with Paystack/Flutterwave integration.

## Features

- User authentication (register, login, profile)
- Browse available numbers with filters
- Shopping cart
- Paystack and Flutterwave payment integration
- Admin interface for managing numbers and sales
- REST API endpoints

## Setup

1. Clone the repository
2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Copy environment variables:
```bash
cp example.env .env
```
Edit `.env` with your payment provider keys.

5. Run migrations:
```bash
python manage.py migrate
```

6. Create a superuser:
```bash
python manage.py createsuperuser
```

7. Run the development server:
```bash
python manage.py runserver
```

Visit http://127.0.0.1:8000/admin/ to add numbers.
Visit http://127.0.0.1:8000/ to use the marketplace.

## Development

The site uses:
- Django 4.2+
- Django REST Framework
- TailwindCSS (via CDN)
- SQLite (for development)

## Test Payments

Use test cards from Paystack/Flutterwave docs for testing.

Example Paystack test card:
- Card number: 4084084084084081
- Expiry: any future date
- CVV: 408