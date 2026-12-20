# Car Dealership Reviews – IBM Full Stack Developer Capstone

A website for a national car dealership with branches across the United States. Customers can find a branch by state, read its reviews, create an account and post their own review. Each review is automatically marked as positive, neutral or negative.

## Features

| User | Can do |
| --- | --- |
| Anyone | View the Home, About Us and Contact Us pages, list dealers, filter them by state and read reviews |
| Signed-in customer | Everything above, plus post a review for any dealer |
| Admin | Manage users, car makes and car models on the Django admin site |

## Architecture

| Part | Technology | Location |
| --- | --- | --- |
| Web pages | React, Bootstrap | `server/frontend` |
| Main application, user accounts and car data | Django, SQLite | `server/djangoproj`, `server/djangoapp` |
| Dealers and reviews service | Node.js, Express, MongoDB, Docker | `server/database` |
| Sentiment analyzer | Python, Flask, NLTK | `server/djangoapp/microservices` |
| Code linting on every push | GitHub Actions | `.github/workflows/main.yml` |
| Deployment | Docker, Kubernetes | `server/Dockerfile`, `server/deployment.yaml` |

The browser only talks to Django. Django fetches dealers, reviews and sentiments from the other two services.

## API

Django (port 8000, prefix `/djangoapp`):

| Endpoint | Purpose |
| --- | --- |
| `POST /register`, `POST /login`, `GET /logout` | User accounts |
| `GET /get_cars` | Car makes and models |
| `GET /get_dealers`, `GET /get_dealers/<state>` | All dealers, or those in one state |
| `GET /dealer/<id>` | One dealer |
| `GET /reviews/dealer/<id>` | Reviews of a dealer, with sentiment |
| `POST /add_review` | Post a review (signed-in users only) |

Dealers and reviews service (port 3030): `/fetchDealers`, `/fetchDealers/<state>`, `/fetchDealer/<id>`, `/fetchReviews`, `/fetchReviews/dealer/<id>`, `/insert_review`

Sentiment analyzer (port 5050 when run locally): `/analyze/<text>`

## Run it locally

You need Docker, Node.js and Python 3.12 or newer.

```bash
cd server
pip install virtualenv
virtualenv djangoenv
source djangoenv/bin/activate
pip install -r requirements.txt
(cd frontend && npm install && npm run build)
python manage.py migrate
python manage.py createsuperuser
./run_local.sh
```

Then open http://localhost:8000.
