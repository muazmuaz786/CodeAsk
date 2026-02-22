# CodeAsk API (Django + DRF)

CodeAsk is a Q&A backend API built with **Django REST Framework**.
It supports questions, answers, image uploads, pagination, caching, and JWT authentication.

---

## 🚀 Features

* Question / Answer system
* Image upload support
* JWT authentication
* Pagination
* Search & ordering
* Soft delete
* Cached question detail
* Optimized queries (select_related / prefetch_related)

---

## 🧱 Tech Stack

* Python
* Django
* Django REST Framework
* SimpleJWT
* SQLite (default)

---

## ⚙️ Installation

```bash
git clone <repo-url>
cd CodeAsk
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

---

## 🗄 Database

```bash
python manage.py migrate
python manage.py createsuperuser
```

---

## ▶️ Run Server

```bash
python manage.py runserver
```

---

## 🔑 Authentication

JWT authentication is used.

### Get token

```
POST /api/token/
```

### Refresh token

```
POST /api/token/refresh/
```

---

## 📚 API Overview

### Questions

* `GET /questions/` → list (paginated)
* `GET /questions/{id}/` → detail
* `POST /questions/` → create
* `PATCH /questions/{id}/` → update
* `DELETE /questions/{id}/` → soft delete

### Answers

* `GET /answers/?question={id}` → paginated answers
* `POST /answers/`
* `PATCH /answers/{id}/`
* `DELETE /answers/{id}/`

---

## 🧠 Architecture

* **QuestionWriteSerializer** → create/update
* **QuestionListSerializer** → lightweight list
* **QuestionDetailSerializer** → detail view
* **AnswerSerializer** → answer logic

---

## 📄 Pagination

Default pagination:

* Page size: 10
* PageNumberPagination

---

## 🛡 Notes

* Soft delete is used instead of hard delete.
* Question detail responses are cached for performance.
* Images are replaced on update.

---

## 📌 Future Improvements

* Unit tests
* Production settings split
* Docker support
* API throttling


## ⚠️ Environment Variables

Create a `.env` file:

SECRET_KEY=your_secret_key
DEBUG=True