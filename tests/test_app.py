import unittest
import tempfile
import os
from unittest.mock import patch

import database


class TestFlaskAPI(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        db_path = os.path.join(
            self.temp_dir.name, "test.db"
        )

        self.patcher = patch.object(
            database, "DATABASE", db_path
        )
        self.patcher.start()

        from app import app

        database.init_db()

        app.config["TESTING"] = True
        self.client = app.test_client()

    def tearDown(self):
        self.patcher.stop()
        self.temp_dir.cleanup()

    def create_test_url(self):
        response = self.client.post(
            "/api/urls",
            json={"url": "https://example.com"}
        )

        self.assertEqual(response.status_code, 201)

        return response.get_json()

    def test_health(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["status"], "healthy"
        )

    def test_homepage(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"URL Shortener", response.data)

    def test_create_url(self):
        data = self.create_test_url()

        self.assertEqual(len(data["short_code"]), 6)
        self.assertEqual(data["clicks"], 0)
        self.assertIn("short_url", data)

    def test_create_invalid_url(self):
        response = self.client.post(
            "/api/urls",
            json={"url": "invalid"}
        )

        self.assertEqual(response.status_code, 400)

    def test_create_missing_url(self):
        response = self.client.post(
            "/api/urls", json={}
        )

        self.assertEqual(response.status_code, 400)

    def test_create_missing_json(self):
        response = self.client.post("/api/urls")

        self.assertEqual(response.status_code, 400)

    def test_create_invalid_json_type(self):
        response = self.client.post(
            "/api/urls", json=["invalid"]
        )

        self.assertEqual(response.status_code, 400)

    def test_list_urls(self):
        self.create_test_url()
        self.create_test_url()

        response = self.client.get("/api/urls")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()), 2)

    def test_list_empty_urls(self):
        response = self.client.get("/api/urls")

        self.assertEqual(response.get_json(), [])

    def test_get_url(self):
        data = self.create_test_url()
        code = data["short_code"]

        response = self.client.get(f"/api/urls/{code}")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["short_code"], code
        )

    def test_get_nonexistent_url(self):
        response = self.client.get("/api/urls/missing")

        self.assertEqual(response.status_code, 404)

    def test_delete_url(self):
        data = self.create_test_url()
        code = data["short_code"]

        response = self.client.delete(f"/api/urls/{code}")
        self.assertEqual(response.status_code, 200)

        response = self.client.get(f"/api/urls/{code}")
        self.assertEqual(response.status_code, 404)

    def test_delete_nonexistent_url(self):
        response = self.client.delete("/api/urls/missing")

        self.assertEqual(response.status_code, 404)

    def test_redirect(self):
        data = self.create_test_url()
        code = data["short_code"]

        response = self.client.get(f"/{code}")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.headers["Location"],
            "https://example.com"
        )

    def test_redirect_nonexistent_url(self):
        response = self.client.get("/missing")

        self.assertEqual(response.status_code, 404)

    def test_click_tracking(self):
        data = self.create_test_url()
        code = data["short_code"]

        for _ in range(3):
            self.client.get(f"/{code}")

        response = self.client.get(f"/api/urls/{code}")

        self.assertEqual(response.get_json()["clicks"], 3)

    def test_redirect_deleted_url(self):
        data = self.create_test_url()
        code = data["short_code"]

        self.client.delete(f"/api/urls/{code}")

        response = self.client.get(f"/{code}")

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()