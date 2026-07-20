# Social Network — React + Django + PostgreSQL

A minimal, working social networking app: register, log in, upload a profile
picture, search for other users, and add friends (with request/accept).

Stack: **React** (frontend) + **Django REST Framework** (API) + **PostgreSQL** (DB).
Images are stored separately from application code/static files, under
`MEDIA_ROOT`, so swapping to S3/Cloudinary later is a one-line config change.

## Project layout

```
social-network/
├── backend/            Django + DRF API
│   ├── config/          settings, urls
│   ├── accounts/        custom User model, auth, profile, search
│   ├── friends/         friend requests + friendships
│   └── requirements.txt
└── frontend/           React app (CRA)
    └── src/
        ├── api/          axios instance w/ JWT refresh
        ├── context/      AuthContext
        ├── components/   NavBar, ProtectedRoute
        └── pages/         Register, Login, Profile, Search, Friends
```

## 1. Backend setup

```bash
cd backend
python -m venv venv && source venv/bin/activate   # or venv\Scripts\activate on Windows
pip install -r requirements.txt

# create a Postgres DB matching backend/.env (or copy .env.example -> .env and edit)
cp .env.example .env
createdb social_network   # or use psql / a GUI

python manage.py migrate
python manage.py createsuperuser   # optional, for /admin/
python manage.py runserver
```

API now runs at `http://localhost:8000/api/`.

## 2. Frontend setup

```bash
cd frontend
cp .env.example .env
npm install
npm start
```

React app runs at `http://localhost:3000`.

## API reference

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register/` | Create account (`username`, `email`, `password`) |
| POST | `/api/auth/login/` | Get JWT pair (`access`, `refresh`) |
| POST | `/api/auth/token/refresh/` | Refresh access token |
| GET | `/api/auth/me/` | Get own profile |
| PATCH | `/api/auth/me/` | Update profile / upload picture (multipart, field `profile_picture_upload`) |
| GET | `/api/auth/search/?q=term` | Search users by username/name |
| POST | `/api/friends/requests/<user_id>/` | Send a friend request (auto-accepts if they already requested you) |
| GET | `/api/friends/requests/incoming/` | List pending requests sent to you |
| POST | `/api/friends/requests/<request_id>/respond/` | Body `{"action": "accept"|"decline"}` |
| GET | `/api/friends/` | List your friends |
| DELETE | `/api/friends/<user_id>/` | Remove a friend |

All endpoints except register/login require `Authorization: Bearer <access_token>`.

## Design notes / how this "starts simple, scales later"

- **Images stored separately**: profile pictures live under `MEDIA_ROOT`
  (`backend/media/profile_pictures/<user_id>/...`), not mixed into the repo
  or static assets. In production, install `django-storages` and point
  `DEFAULT_FILE_STORAGE` at S3/GCS/Cloudinary — no other code changes needed
  since views/serializers only ever reference `.url`.
- **Auth**: stateless JWT (SimpleJWT) so the API can scale horizontally
  without sticky sessions.
- **Friend model**: uses a request/accept flow (`FriendRequest` ->
  `Friendship`) rather than instant one-way adds, which avoids one-sided
  "friendships" and mirrors how real social networks work, while staying
  simple (2 small models, no extra services).
- **Next steps to scale**: add Redis caching for hot profile/friend-list
  reads, move media to object storage + CDN, add pagination/infinite scroll
  to search and friend lists (DRF pagination is already wired in), add
  WebSocket/notification service for real-time friend-request alerts, and
  containerize with Docker Compose (Postgres + Django + Nginx + React build).

## What's intentionally left out (MVP scope)

- Email verification / password reset
- Posts, comments, likes, news feed
- Rate limiting / throttling
- Docker Compose file (straightforward to add once you're ready to deploy)

These are natural "phase 2" additions once the core account/friend flow is
solid.
