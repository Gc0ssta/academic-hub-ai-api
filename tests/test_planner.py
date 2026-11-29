from copy import deepcopy

import pytest
from pydantic import ValidationError

from app.planner import build_plan
from app.schemas import ActivityRead, StudyPlanCreate


def activity(identifier, duration, **changes):
    return ActivityRead(**{
        "id": identifier, "title": "SQL", "subject": "BD", "kind": "video",
        "duration_minutes": duration, "position": identifier, "completed": False,
        **changes,
    })


def request(minutes, speed=1):
    return StudyPlanCreate.model_validate({
        "objective": "Aprender SQL", "speed": speed,
        "availability": [
            {"date": f"2026-11-{23 + i:02}", "minutes": value}
            for i, value in enumerate(minutes)
        ],
    })


def ids(plan):
    return [[item.activity_id for item in day.items] for day in plan.days]


def test_speed_affects_only_videos_and_completed_activities_are_excluded():
    activities = [activity(1, 30), activity(2, 10, kind="review"), activity(3, 50, completed=True)]
    plan = build_plan(activities, request([25], speed=2))
    assert ids(plan) == [[1, 2]]
    assert [item.planned_minutes for item in plan.days[0].items] == [15, 10]
    assert plan.days[0].remaining_minutes == 0
    assert plan.unscheduled_activity_ids == []


def test_original_business_example_total_capacity_does_not_guarantee_fit():
    activities = [activity(1, 20), activity(2, 15), activity(3, 10, kind="review"),
                  activity(4, 20), activity(5, 10), activity(6, 10, kind="review")]
    plan = build_plan(activities, request([25, 0, 40, 35]))
    assert ids(plan) == [[1], [], [2, 3], [4, 5]]
    assert [day.remaining_minutes for day in plan.days] == [5, 0, 15, 5]
    assert plan.unscheduled_activity_ids == [6]


def test_moves_whole_activity_to_later_day_without_skipping():
    plan = build_plan([activity(1, 30), activity(2, 5)], request([20, 35]))
    assert ids(plan) == [[], [1, 2]]
    assert plan.days[0].remaining_minutes == 20


def test_first_activity_that_never_fits_blocks_following_ones():
    plan = build_plan([activity(1, 40), activity(2, 5)], request([20, 30]))
    assert ids(plan) == [[], []]
    assert plan.unscheduled_activity_ids == [1, 2]


def test_pending_review_cannot_be_skipped_for_next_video():
    plan = build_plan([activity(1, 10, kind="review"), activity(2, 5)], request([5, 10]))
    assert ids(plan) == [[], [1]]
    assert plan.unscheduled_activity_ids == [2]


@pytest.mark.parametrize("activities", [[], [activity(1, 20, completed=True)]])
def test_no_pending_activities_preserves_all_days(activities):
    plan = build_plan(activities, request([0, 30]))
    assert ids(plan) == [[], []]
    assert [day.remaining_minutes for day in plan.days] == [0, 30]
    assert plan.unscheduled_activity_ids == []


def test_zero_availability_leaves_all_pending():
    plan = build_plan([activity(1, 10)], request([0, 0]))
    assert ids(plan) == [[], []]
    assert plan.unscheduled_activity_ids == [1]


def test_orders_dates_and_positions_and_never_mutates_inputs():
    activities = [activity(1, 10, position=2), activity(2, 10, position=1)]
    inputs = request([10, 10])
    inputs.availability.reverse()
    original = deepcopy((activities, inputs))
    plan = build_plan(activities, inputs)
    assert ids(plan) == [[2], [1]]
    assert [day.date for day in plan.days] == sorted(day.date for day in inputs.availability)
    assert (activities, inputs) == original
    assert build_plan(activities, inputs) == plan


def test_new_calculation_uses_updated_progress():
    activities = [activity(1, 20), activity(2, 10)]
    assert ids(build_plan(activities, request([20]))) == [[1]]
    activities[0].completed = True
    result = build_plan(activities, request([20]))
    assert ids(result) == [[2]]
    assert result.unscheduled_activity_ids == []
    assert activities[0].duration_minutes == 20


def test_rounding_is_conservative_and_decimal_sums_fit_exactly():
    result = build_plan([activity(1, 0.1), activity(2, 0.2)], request([0.3]))
    assert ids(result) == [[1, 2]]
    assert result.days[0].planned_minutes == 0.3
    assert result.days[0].remaining_minutes == 0
    result = build_plan([activity(1, 10)], request([3.339, 3.34], speed=3))
    assert ids(result) == [[], [1]]
    assert result.days[0].available_minutes == 3.33
    assert result.days[1].planned_minutes == 3.34


def test_extreme_positive_speed_does_not_produce_zero_or_infinite_items():
    assert build_plan([activity(1, 1440)], request([1440], speed=1e-300)).unscheduled_activity_ids == [1]
    result = build_plan([activity(1, 1)], request([1], speed=1e300))
    assert result.days[0].items[0].planned_minutes == 0.01


@pytest.mark.parametrize("changes", [{"id": 1}, {"position": 1}])
def test_duplicate_identifiers_or_positions_are_rejected(changes):
    with pytest.raises(ValueError):
        build_plan([activity(1, 10), activity(2, 10, **changes)], request([60]))


@pytest.mark.parametrize("speed", [0, -1, True, "2", float("inf"), float("nan")])
def test_invalid_speed_is_rejected(speed):
    with pytest.raises(ValidationError):
        request([30], speed)


@pytest.mark.parametrize("minutes", [-1, 1441, True, "30", float("inf"), float("nan")])
def test_invalid_capacity_is_rejected(minutes):
    with pytest.raises(ValidationError):
        request([minutes])


@pytest.mark.parametrize("availability", [
    [],
    [{"date": "2026-11-29", "minutes": 30}] * 2,
    [{"date": "2026-11-23", "minutes": 30}, {"date": "2026-11-30", "minutes": 30}],
    [{"date": "2026-11-31", "minutes": 30}],
    [{"date": f"2026-11-{i + 1:02}", "minutes": 30} for i in range(8)],
])
def test_invalid_calendar_is_rejected(availability):
    with pytest.raises(ValidationError):
        StudyPlanCreate(objective="SQL", availability=availability)


def test_seven_day_boundary_and_missing_dates_are_allowed():
    result = build_plan([activity(1, 10)], StudyPlanCreate.model_validate({
        "objective": " SQL ", "availability": [
            {"date": "2026-11-29", "minutes": 0},
            {"date": "2026-12-05", "minutes": 10},
        ],
    }))
    assert result.objective == "SQL"
    assert ids(result) == [[], [1]]


@pytest.mark.parametrize("objective", ["", "   ", "a" * 501])
def test_invalid_objective_is_rejected(objective):
    with pytest.raises(ValidationError):
        StudyPlanCreate(objective=objective, availability=[{"date": "2026-11-29", "minutes": 30}])
