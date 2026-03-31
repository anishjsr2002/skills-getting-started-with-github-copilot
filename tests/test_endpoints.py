"""
Test suite for FastAPI endpoints using the AAA (Arrange-Act-Assert) pattern.
"""

import pytest


class TestGetActivities:
    """Tests for GET /activities endpoint"""

    def test_get_activities_returns_all_activities(self, client, clean_activities):
        """
        Arrange: No setup needed, activities are pre-populated in fixture
        Act: Send GET request to /activities
        Assert: Response status is 200 and body contains all activities
        """
        # Act
        response = client.get("/activities")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "Chess Club" in data
        assert "Programming Class" in data
        assert "Gym Class" in data

    def test_get_activities_includes_participants(self, client, clean_activities):
        """
        Arrange: Activities with participants are pre-populated
        Act: Send GET request to /activities
        Assert: Each activity contains a participants list
        """
        # Act
        response = client.get("/activities")

        # Assert
        data = response.json()
        for activity_name, activity_data in data.items():
            assert "participants" in activity_data
            assert isinstance(activity_data["participants"], list)

    def test_get_activities_returns_activity_details(self, client, clean_activities):
        """
        Arrange: Activities are pre-populated with complete details
        Act: Send GET request to /activities
        Assert: Response contains all required fields for each activity
        """
        # Act
        response = client.get("/activities")

        # Assert
        data = response.json()
        for activity_name, activity_data in data.items():
            assert "description" in activity_data
            assert "schedule" in activity_data
            assert "max_participants" in activity_data
            assert "participants" in activity_data


class TestSignupForActivity:
    """Tests for POST /activities/{activity_name}/signup endpoint"""

    def test_signup_successful_adds_participant(self, client, clean_activities):
        """
        Arrange: An activity exists and a new email is provided
        Act: Send POST request to signup with new email
        Assert: Response is 200, participant is added to activity
        """
        # Arrange
        activity_name = "Chess Club"
        email = "student@mergington.edu"

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 200
        assert email in clean_activities[activity_name]["participants"]
        assert response.json()["message"] == f"Signed up {email} for {activity_name}"

    def test_signup_duplicate_returns_400_error(self, client, clean_activities):
        """
        Arrange: A student is already registered for an activity
        Act: Send POST request to signup with same email again
        Assert: Response is 400 with error detail about already signed up
        """
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Already in participants

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"].lower()

    def test_signup_nonexistent_activity_returns_404(self, client, clean_activities):
        """
        Arrange: An activity does not exist
        Act: Send POST request to signup for non-existent activity
        Assert: Response is 404 with error detail about activity not found
        """
        # Arrange
        activity_name = "NonExistent Activity"
        email = "student@mergington.edu"

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_signup_increases_participant_count(self, client, clean_activities):
        """
        Arrange: An activity has an initial number of participants
        Act: Send POST request to signup a new participant
        Assert: Participant count increases by 1
        """
        # Arrange
        activity_name = "Programming Class"
        initial_count = len(clean_activities[activity_name]["participants"])
        email = "newstudent@mergington.edu"

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 200
        new_count = len(clean_activities[activity_name]["participants"])
        assert new_count == initial_count + 1


class TestUnregisterFromActivity:
    """Tests for DELETE /activities/{activity_name}/unregister endpoint"""

    def test_unregister_successful_removes_participant(self, client, clean_activities):
        """
        Arrange: A student is registered for an activity
        Act: Send DELETE request to unregister that student
        Assert: Response is 200 and participant is removed from activity
        """
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Already in participants

        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 200
        assert email not in clean_activities[activity_name]["participants"]
        assert response.json()["message"] == f"Unregistered {email} from {activity_name}"

    def test_unregister_nonexistent_activity_returns_404(self, client, clean_activities):
        """
        Arrange: An activity does not exist
        Act: Send DELETE request to unregister from non-existent activity
        Assert: Response is 404 with error detail
        """
        # Arrange
        activity_name = "NonExistent Activity"
        email = "student@mergington.edu"

        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_unregister_unregistered_student_returns_400(self, client, clean_activities):
        """
        Arrange: A student is not registered for an activity
        Act: Send DELETE request to unregister that student
        Assert: Response is 400 with error detail
        """
        # Arrange
        activity_name = "Chess Club"
        email = "notregistered@mergington.edu"  # Not in participants

        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 400
        assert "not registered" in response.json()["detail"].lower()

    def test_unregister_decreases_participant_count(self, client, clean_activities):
        """
        Arrange: A student is registered for an activity
        Act: Send DELETE request to unregister that student
        Assert: Participant count decreases by 1
        """
        # Arrange
        activity_name = "Gym Class"
        initial_count = len(clean_activities[activity_name]["participants"])
        email = "john@mergington.edu"  # Already in participants

        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 200
        new_count = len(clean_activities[activity_name]["participants"])
        assert new_count == initial_count - 1
