from .models import CarMake, CarModel

CAR_MAKES = [
    {"name": "NISSAN", "description": "Great cars. Japanese technology"},
    {"name": "Mercedes", "description": "Great cars. German technology"},
    {"name": "Audi", "description": "Great cars. German technology"},
    {"name": "Kia", "description": "Great cars. Korean technology"},
    {"name": "Toyota", "description": "Great cars. Japanese technology"},
]

# (car make, model name, type, dealer id)
CAR_MODELS = [
    ("NISSAN", "Pathfinder", "SUV", 1),
    ("NISSAN", "Qashqai", "SUV", 2),
    ("NISSAN", "XTRAIL", "SUV", 3),
    ("Mercedes", "A-Class", "SUV", 4),
    ("Mercedes", "C-Class", "SUV", 5),
    ("Mercedes", "E-Class", "SUV", 6),
    ("Audi", "A4", "SUV", 7),
    ("Audi", "A5", "SUV", 8),
    ("Audi", "A6", "SUV", 9),
    ("Kia", "Sorrento", "SUV", 10),
    ("Kia", "Carnival", "SUV", 11),
    ("Kia", "Cerato", "Sedan", 12),
    ("Toyota", "Corolla", "Sedan", 13),
    ("Toyota", "Camry", "Sedan", 14),
    ("Toyota", "Kluger", "SUV", 15),
]


def initiate():
    """Fill the empty car tables with sample data."""
    makes = {
        data["name"]: CarMake.objects.create(**data) for data in CAR_MAKES
    }
    for make, name, car_type, dealer_id in CAR_MODELS:
        CarModel.objects.create(
            car_make=makes[make], name=name, type=car_type,
            year=2023, dealer_id=dealer_id)
