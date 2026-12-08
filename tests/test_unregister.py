import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def test_unregister_removes_only_the_selected_student_from_the_selected_activity(self):
        test_activities = {
            "Test Club": {"participants": ["student+one@example.com", "other@example.com"]},
            "Other Club": {"participants": ["student+one@example.com"]},
        }
        with patch.dict(activities, test_activities, clear=True):
            client = TestClient(app)
            response = client.delete(
                "/activities/Test Club/signup",
                params={"email": "student+one@example.com"},
            )

            self.assertEqual(response.status_code, 200)
            self.assertEqual(activities["Test Club"]["participants"], ["other@example.com"])
            self.assertEqual(activities["Other Club"]["participants"], ["student+one@example.com"])
            self.assertEqual(
                client.get("/activities").json()["Test Club"]["participants"],
                ["other@example.com"],
            )
            self.assertEqual(
                client.post(
                    "/activities/Test Club/signup",
                    params={"email": "student+one@example.com"},
                ).status_code,
                200,
            )

    def test_unregister_rejects_unknown_activity_or_student(self):
        with patch.dict(activities, {"Test Club": {"participants": ["other@example.com"]}}, clear=True):
            client = TestClient(app)
            params = {"email": "student@example.com"}

            missing_activity = client.delete("/activities/Missing/signup", params=params)
            missing_student = client.delete("/activities/Test Club/signup", params=params)

            self.assertEqual(missing_activity.status_code, 404)
            self.assertEqual(missing_student.status_code, 404)
            self.assertEqual(activities["Test Club"]["participants"], ["other@example.com"])


if __name__ == "__main__":
    unittest.main()
