from src.app import activities


def test_root_redirects_to_static_index(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_seeded_data(client):
    response = client.get("/activities")

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 9
    assert body["Chess Club"]["max_participants"] == 12
    assert "michael@mergington.edu" in body["Chess Club"]["participants"]


def test_signup_adds_participant(client, activity_name, student_email):
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": student_email},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {student_email} for {activity_name}"
    }
    assert student_email in activities[activity_name]["participants"]


def test_signup_rejects_duplicate_participant(client, activity_name):
    email = activities[activity_name]["participants"][0]
    initial_count = activities[activity_name]["participants"].count(email)

    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert activities[activity_name]["participants"].count(email) == initial_count


def test_signup_rejects_unknown_activity(client, student_email):
    response = client.post(
        "/activities/Unknown Activity/signup",
        params={"email": student_email},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_requires_email(client, activity_name):
    response = client.post(f"/activities/{activity_name}/signup")

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "email"]


def test_signup_rejects_malformed_email(client, activity_name):
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": "not-an-email"},
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "email"]


def test_signup_rejects_full_activity(client, activity_name, student_email):
    activity = activities[activity_name]
    activity["participants"] = [
        f"student{index}@example.com"
        for index in range(activity["max_participants"])
    ]
    participants_before = activity["participants"].copy()

    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": student_email},
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Activity is full"
    assert activity["participants"] == participants_before


def test_unregister_removes_participant(client, activity_name):
    email = activities[activity_name]["participants"][0]
    other_participants = set(activities[activity_name]["participants"][1:])

    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from {activity_name}"
    }
    assert email not in activities[activity_name]["participants"]
    assert other_participants.issubset(activities[activity_name]["participants"])


def test_unregister_rejects_unknown_activity(client, student_email):
    response = client.delete(
        "/activities/Unknown Activity/signup",
        params={"email": student_email},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_rejects_unenrolled_participant(
    client, activity_name, student_email
):
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": student_email},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_unregister_requires_email(client, activity_name):
    response = client.delete(f"/activities/{activity_name}/signup")

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "email"]


def test_unregister_rejects_malformed_email(client, activity_name):
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": "not-an-email"},
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "email"]