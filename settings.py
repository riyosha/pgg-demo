from os import environ
import dj_database_url
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SESSION_CONFIGS = [
    dict(
        name="public_goods_game",
        display_name="Public goods game",
        num_demo_participants=3,
        app_sequence=["public_goods_game"],
        num_rounds=2,
        # Add payment settings
        participation_fee=10.00,  # Base payment
        real_world_currency_per_point=0.01,  # Bonus conversion
        mturk_hit_settings=dict(
            keywords="experiment, decision making, psychology",
            title="Decision Making Experiment (15-20 minutes)",
            description="Make decisions in a group setting about resource sharing",
            frame_height=600,
            template="global/mturk_template.html",
            minutes_allotted_per_assignment=30,
            expiration_hours=24,
            qualification_requirements=[
                # Add qualifications like approval rate, location, etc.
                {
                    "QualificationTypeId": "000000000000000000L0",  # Approval rate
                    "Comparator": "GreaterThanOrEqualTo",
                    "IntegerValues": [95],
                },
                {
                    "QualificationTypeId": "00000000000000000071",  # Location (US)
                    "Comparator": "EqualTo",
                    "LocaleValues": [{"Country": "US"}],
                },
            ],
        ),
    )
]

SESSION_CONFIG_DEFAULTS = dict(
    real_world_currency_per_point=0.01,
    participation_fee=0.00,
    doc="",
)

PARTICIPANT_FIELDS = []
SESSION_FIELDS = []

# ISO-639 code
# for example: de, fr, ja, ko, zh-hans
LANGUAGE_CODE = "en"
# e.g. EUR, GBP, CNY, JPY
REAL_WORLD_CURRENCY_CODE = "USD"
USE_POINTS = True

ADMIN_USERNAME = "admin"
# for security, best to set admin password in an environment variable
ADMIN_PASSWORD = environ.get("OTREE_ADMIN_PASSWORD")

DEMO_PAGE_INTRO_HTML = """ """

SECRET_KEY = "7790715217501"

# production settings
OTREE_PRODUCTION = os.environ.get("OTREE_PRODUCTION") not in {None, "", "0", "False"}

if OTREE_PRODUCTION:
    # Production database
    DATABASES = {"default": dj_database_url.config(default="sqlite:///db.sqlite3")}
    DEBUG = False
    ALLOWED_HOSTS = ["*"]

    # Security settings
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
else:
    # Your existing local settings
    DEBUG = False
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }


"""
# Mturk credentials
AWS_ACCESS_KEY_ID = environ.get('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = environ.get('AWS_SECRET_ACCESS_KEY')

# MTurk settings
MTurk_SANDBOX = True  # Start with sandbox for testing


# Database credentials

DATABASES = {
    'default': dj_database_url.config(
        default='sqlite:///db.sqlite3',
        conn_max_age=600,
        conn_health_checks=True,
    )
}

# MTurk settings
OTREE_PRODUCTION = True
MTurk_SANDBOX = False  # Set to True for testing
"""
