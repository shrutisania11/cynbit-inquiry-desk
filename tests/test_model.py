import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from model import analyze, find_budget, find_urgency, train

model = train()


def test_budget_formats():
    assert find_budget("budget 15k hai") == 15000
    assert find_budget("rs 20000 tak") == 20000
    assert find_budget("around 2 lakh") == 200000
    assert find_budget("need a 5 page website") is None


def test_urgency():
    assert find_urgency("please do it asap")[0] == "High"
    assert find_urgency("jaldi chahiye")[0] == "High"
    assert find_urgency("download the brochure")[0] == "Normal"


def test_routing_obvious_cases():
    assert analyze(model, "website banwani hai meri dukaan ke liye")["service"] == "website"
    assert analyze(model, "android app chahiye")["service"] == "mobile_app"
    assert analyze(model, "google ranking improve karni hai SEO")["service"] == "seo_marketing"
