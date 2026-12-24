"""Tests for the scoring formula and the recommendation text."""
import pytest

from app.main import calculate_playability, get_recommendation


def test_ideal_conditions_score_ten():
    assert calculate_playability(74, 5, 0, 50) == 10


def test_worst_conditions_score_one():
    assert calculate_playability(20, 40, 100, 80) == 1


def test_readme_example_score():
    assert calculate_playability(74.1, 6.2, 10, 61.3) == 9.6


@pytest.mark.parametrize(
    "worse",
    [
        {"temperature_f": 95},
        {"temperature_f": 45},
        {"wind_mph": 20},
        {"precip_probability": 60},
        {"dewpoint_f": 70},
    ],
)
def test_each_factor_lowers_the_score(worse):
    ideal = {"temperature_f": 74, "wind_mph": 5, "precip_probability": 0, "dewpoint_f": 50}
    assert calculate_playability(**{**ideal, **worse}) < calculate_playability(**ideal)


@pytest.mark.parametrize("temperature_f", [-20, 40, 60, 74, 90, 113, 130])
@pytest.mark.parametrize("wind_mph", [0, 8, 25, 60])
@pytest.mark.parametrize("precip_probability", [0, 15, 80, 100])
def test_score_stays_between_one_and_ten(temperature_f, wind_mph, precip_probability):
    score = calculate_playability(temperature_f, wind_mph, precip_probability, 60)
    assert 1 <= score <= 10


@pytest.mark.parametrize(
    "score, phrase",
    [(8, "Perfect"), (7.9, "Decent"), (6, "Decent"), (5.9, "indoors"), (4, "indoors"), (3.9, "Stay inside")],
)
def test_recommendation_cutoffs(score, phrase):
    assert phrase in get_recommendation(score)
