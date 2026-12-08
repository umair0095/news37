from django.test import TestCase
from django.urls import reverse


class ApiRoutingTests(TestCase):
    def test_api_root_links_to_entry_points(self) -> None:
        response = self.client.get("/api/")
        self.assertEqual(response.status_code, 200)
        links = response.json()["links"]
        self.assertEqual(links["articles"], reverse("news:article-list"))
        self.assertEqual(links["login"], reverse("accounts:login"))

    def test_unknown_api_path_returns_json_404(self) -> None:
        response = self.client.get("/api/does-not-exist/")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertIn("__all__", response.json()["errors"])

