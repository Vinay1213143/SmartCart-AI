# SmartCart AI — Django E-commerce Demo

SmartCart AI is an executable educational marketplace starter built with Python 3.11+, Django 5, Django REST Framework, MySQL 8, Bootstrap 5 and a small scikit-learn recommendation component.

## Implemented in this package

- Customer registration, login/logout, Django password reset flow (console email backend), profile and multiple delivery addresses.
- Product categories, brands, catalogue, search/filter/sort, product detail, stock and discount price.
- Session-authenticated cart, wishlist, cart quantity validation and persistent user data.
- Checkout with COD or clearly-labelled mock method, coupon validation, tax/shipping calculation, order history/detail/cancellation.
- Reviews with simple transparent keyword sentiment label.
- Seller application workflow (admin approval field), staff dashboard, Django admin.
- In-app order notifications, recently viewed products, search autocomplete.
- REST endpoints for products and categories.
- TF-IDF content similarity helper and a model training script.
- Local fallback shopping assistant for budget/product queries and signed-in user's latest order status.
- MySQL configuration via `.env`, optional SQLite mode for quick local evaluation.

## Important scope and production notes

This is a runnable portfolio/teaching baseline, not a claim that every enterprise marketplace feature in the supplied master specification is production-complete. Payment gateway settlement, real email/SMS delivery, email verification, seller product tenancy, returns/refunds, invoice generation, multi-variant inventory, collaborative filtering, demand forecasting, deep-learning training, and external LLM integration need provider credentials, datasets, or additional implementation before production use. The included mock payment option does **not** charge a card or mark a real payment successful. Do not enter card details. The assistant currently uses a local rule-based fallback; `LLM_API_KEY` is reserved for future provider integration.

## Windows setup

1. Install Python 3.11+ and MySQL 8.
2. Create the database:
   ```sql
   CREATE DATABASE smartcart_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
3. Open this project folder and create a virtual environment:
   ```bat
   py -3.11 -m venv .venv
   .venv\Scripts\activate
   ```
4. Install dependencies:
   ```bat
   pip install -r requirements.txt
   ```
   If `mysqlclient` is difficult to install on your Windows setup, install the MySQL client build tools or temporarily set `DB_ENGINE=sqlite` in `.env` for a local demonstration.
5. Copy `.env.example` to `.env` and set your MySQL username/password and a unique `SECRET_KEY`.
6. Create schema and a staff user:
   ```bat
   python manage.py makemigrations store
   python manage.py migrate
   python manage.py createsuperuser
   ```
7. Load demo catalogue:
   ```bat
   python scripts\seed_data.py
   ```
8. Run:
   ```bat
   python manage.py runserver
   ```
9. Open `http://127.0.0.1:8000/`. Admin: `http://127.0.0.1:8000/admin/`.

## Quick SQLite evaluation (no MySQL service)

Copy `.env.example` to `.env`, set `DB_ENGINE=sqlite`, then run the migration, seed and server commands above. The default project configuration is MySQL as requested.

## Tests and checks

```bat
python manage.py check
python manage.py test
python scripts\test_project.py
```

The package-generation process only performs source compilation and ZIP integrity checks. Django runtime tests must be run in your configured environment.

## REST API

- `GET /api/products/`
- `GET /api/products/?q=laptop`
- `GET /api/categories/`

## ML utility

After seeding products:
```bat
python scripts\train_models.py
```
This trains and saves a TF-IDF catalogue representation to `ml_models/product_tfidf.joblib`. The runtime helper `store.ml.similar_products(product)` computes content-based similar products from the current catalogue.

## Security checklist before deployment

Set `DEBUG=False`, a strong `SECRET_KEY`, production `ALLOWED_HOSTS`, HTTPS, secure cookie settings, a real transactional email provider, database backups, object storage for uploads, rate limits, monitoring and payment-provider webhook verification. Review privacy, consumer, tax and marketplace obligations for your deployment jurisdiction.
