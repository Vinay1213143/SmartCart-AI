@echo off
py -3.11 -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
if not exist .env copy .env.example .env
echo Edit .env, create MySQL database, then run:
echo python manage.py makemigrations store
echo python manage.py migrate
echo python manage.py createsuperuser
echo python scripts\seed_data.py
echo python manage.py runserver
