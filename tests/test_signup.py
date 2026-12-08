import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class SignupTests(unittest.TestCase):
    def test_duplicate_signup_is_rejected(self):
        test_activities = {
            "Test Club": {"participants": []},
            "Other Club": {"participants": []},
        }
        with patch.dict(activities, test_activities, clear=True):
            client = TestClient(app)
            params = {"email": "student@example.com"}

            first = client.post("/activities/Test Club/signup", params=params)
            duplicate = client.post("/activities/Test Club/signup", params=params)
            other = client.post("/activities/Other Club/signup", params=params)

            self.assertEqual(first.status_code, 200)
            self.assertEqual(duplicate.status_code, 400)
            self.assertEqual(duplicate.json()["detail"], "Student is already signed up for this activity")
            self.assertEqual(activities["Test Club"]["participants"], ["student@example.com"])
            self.assertEqual(other.status_code, 200)


if __name__ == "__main__":
    unittest.main()
