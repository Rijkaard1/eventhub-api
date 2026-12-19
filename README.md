# EventHub Backend API

Tech conference management backend built with **Django 5.2** and **Django REST Framework**.

## Features
- Custom user model with **email login** (`AbstractUser`, `USERNAME_FIELD = "email"`)
- Models: `Category`, `Event`, `Registration`
- ORM optimization: `select_related` + `prefetch_related` in a custom manager (fixes N+1)
- Advanced lookups: `Q` objects (price < 50 OR category `webdev`) and `F` expressions (registered > `max_capacity`)
- REST API with full CRUD, filtering, search and ordering

## Setup
```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_data   # sample data
python manage.py runserver
```

## Endpoints
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/events/` | List (filter: `?category=webdev&min_price=40&max_price=100`, search: `?search=django`) |
| POST | `/api/events/` | Create (201) |
| GET | `/api/events/{id}/` | Retrieve (200 / 404) |
| PUT/PATCH | `/api/events/{id}/` | Update (200 / 400) |
| DELETE | `/api/events/{id}/` | Delete (204) |
| GET | `/api/events/cheap-or-webdev/` | Q object query |
| GET | `/api/events/over-capacity/` | F expression query |
| GET | `/api/categories/` | List categories |

## Demo of ORM queries
```bash
python manage.py demo_queries
```

## API tests
Import `postman/EventHub_API_Tests.postman_collection.json` into Postman and run the collection
(base URL variable: `http://127.0.0.1:8000`).
