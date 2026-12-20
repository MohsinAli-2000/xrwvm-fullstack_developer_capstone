import json
import logging

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import CarMake, CarModel
from .populate import initiate
from .restapis import analyze_review_sentiments, get_request, post_review

# Get an instance of a logger
logger = logging.getLogger(__name__)


@csrf_exempt
def login_user(request):
    """Sign a user in."""
    data = json.loads(request.body)
    username = data['userName']
    password = data['password']
    # authenticate() returns None if the credentials are wrong
    user = authenticate(username=username, password=password)
    data = {"userName": username}
    if user is not None:
        login(request, user)
        data = {"userName": username, "status": "Authenticated"}
    return JsonResponse(data)


def logout_request(request):
    """Sign the current user out."""
    logout(request)
    return JsonResponse({"userName": ""})


@csrf_exempt
def registration(request):
    """Create an account and sign the new user in."""
    data = json.loads(request.body)
    username = data['userName']
    if User.objects.filter(username=username).exists():
        return JsonResponse(
            {"userName": username, "error": "Already Registered"})

    # create_user() stores a hash of the password, never the password itself
    user = User.objects.create_user(
        username=username,
        first_name=data['firstName'],
        last_name=data['lastName'],
        email=data['email'],
        password=data['password'])
    login(request, user)
    return JsonResponse({"userName": username, "status": "Authenticated"})


def get_cars(request):
    """List the car makes and models."""
    if not CarMake.objects.exists():
        initiate()
    car_models = CarModel.objects.select_related('car_make')
    cars = [
        {"CarModel": car_model.name, "CarMake": car_model.car_make.name}
        for car_model in car_models
    ]
    return JsonResponse({"CarModels": cars})


def get_dealerships(request, state="All"):
    """List all dealers, or only those of one state."""
    if state == "All":
        endpoint = "/fetchDealers"
    else:
        endpoint = "/fetchDealers/" + state
    dealerships = get_request(endpoint)
    return JsonResponse({"status": 200, "dealers": dealerships or []})


def get_dealer_details(request, dealer_id):
    """Return one dealer."""
    dealership = get_request(f"/fetchDealer/{dealer_id}")
    return JsonResponse({"status": 200, "dealer": dealership or []})


def get_dealer_reviews(request, dealer_id):
    """Return the reviews of a dealer, each with its sentiment."""
    reviews = get_request(f"/fetchReviews/dealer/{dealer_id}") or []
    for review_detail in reviews:
        result = analyze_review_sentiments(review_detail['review'])
        # Still show the review if the sentiment service is down
        review_detail['sentiment'] = (
            result['sentiment'] if result else "neutral")
    return JsonResponse({"status": 200, "reviews": reviews})


@csrf_exempt
def add_review(request):
    """Save a review written by the signed-in user."""
    if request.user.is_anonymous:
        return JsonResponse({"status": 403, "message": "Unauthorized"})

    data = json.loads(request.body)
    # Use the account's name, so nobody can post under someone else's name
    data['name'] = request.user.get_full_name() or request.user.username
    if post_review(data) is None:
        return JsonResponse(
            {"status": 500, "message": "Error in posting review"})
    return JsonResponse({"status": 200})
