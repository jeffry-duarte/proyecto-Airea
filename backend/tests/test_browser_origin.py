import os
import unittest
from httpx import ASGITransport, AsyncClient
from starlette.responses import Response


os.environ["NODE_ENV"] = "production"
os.environ["AIREA_PUBLIC_ORIGINS"] = "https://airea-ui.example"
os.environ["AIREA_SECURE_COOKIES"] = "true"

from backend.airea_api.api.dependencies import set_session_cookie
from backend.airea_api.main import app


class BrowserOriginTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.client = AsyncClient(
            transport=ASGITransport(app=app),
            base_url="https://api.example",
        )

    async def asyncTearDown(self) -> None:
        await self.client.aclose()

    async def test_preflight_allows_configured_frontend_with_credentials(self) -> None:
        response = await self.client.options(
            "/api/auth/login",
            headers={
                "Origin": "https://airea-ui.example",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.headers["access-control-allow-origin"],
            "https://airea-ui.example",
        )
        self.assertEqual(
            response.headers["access-control-allow-credentials"], "true"
        )

    async def test_preflight_rejects_unconfigured_origin(self) -> None:
        response = await self.client.options(
            "/api/auth/login",
            headers={
                "Origin": "https://attacker.example",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertNotIn("access-control-allow-origin", response.headers)

    def test_external_session_cookie_is_secure_and_cross_site(self) -> None:
        response = Response()

        set_session_cookie(response, "test-token")

        cookie = response.headers["set-cookie"]
        self.assertIn("SameSite=none", cookie)
        self.assertIn("Secure", cookie)
