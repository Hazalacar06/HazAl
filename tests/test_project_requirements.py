import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

from app import create_app


FIXTURE_CONTENTS = (
    {
        "title": "İçerik Eşleşme QA: TestArama-20261229",
        "description": "AçıklamaYalnızca-20261229",
        "info": "BilgiYalnızca-20261229",
    },
    {
        "title": "Makine Öğrenmesi QA: İkinci İçerik",
        "description": "İkinci açıklama",
        "info": "İkinci bilgi",
    },
)


class ProjectRequirementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.TemporaryDirectory()
        cls.database_path = Path(cls.temp_dir.name) / "project-tests.db"
        cls.app_config = {
            "TESTING": True,
            "SECRET_KEY": "project-requirement-tests",
            "DATABASE": str(cls.database_path),
            "SMTP_HOST": "",
            "SMTP_FROM": "",
        }
        cls.app = create_app(cls.app_config)
        client = cls.app.test_client()
        for content in FIXTURE_CONTENTS:
            response = client.post("/api/icerikler", json=content)
            if response.status_code != 201:
                raise AssertionError(
                    f"Could not create fixture content: {response.get_data(as_text=True)}"
                )

        cls.server = make_server("127.0.0.1", 0, cls.app, threaded=True)
        cls.server_thread = threading.Thread(
            target=cls.server.serve_forever,
            daemon=True,
        )
        cls.server_thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"

        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "server_thread", None) and cls.server_thread.is_alive():
            cls.server.shutdown()
            cls.server_thread.join(timeout=5)
        if getattr(cls, "server", None):
            cls.server.server_close()
        if getattr(cls, "browser", None):
            cls.browser.close()
        if getattr(cls, "playwright", None):
            cls.playwright.stop()
        if getattr(cls, "temp_dir", None):
            cls.temp_dir.cleanup()

    def open_page(self, path="/", viewport=None):
        page = self.browser.new_page(
            viewport=viewport or {"width": 1280, "height": 900}
        )
        page.goto(f"{self.base_url}{path}", wait_until="networkidle")
        return page

    def test_homepage_stats_use_database_values_instead_of_unverified_claims(self):
        page = self.open_page("/")
        try:
            values = [
                value.inner_text()
                for value in page.locator(".home-stat-copy strong").all()
            ]
            self.assertEqual(values, ["2", "2", "2", "SQLite"])
            for unsupported_claim in ("10,000+", "200+", "50+", "98%"):
                self.assertNotIn(unsupported_claim, page.locator(".home-stats").inner_text())
        finally:
            page.close()

    def test_t1_search_matches_titles_not_description_or_info(self):
        page = self.browser.new_page(viewport={"width": 1280, "height": 900})
        api_requests = []
        page.on(
            "request",
            lambda request: api_requests.append(request.url)
            if request.url.endswith("/api/icerikler")
            else None,
        )
        page.goto(f"{self.base_url}/icerikler", wait_until="networkidle")
        try:
            self.assertEqual(len(api_requests), 1)
            search = page.locator("#content-search")
            search.fill("İçerik Eşleşme QA")
            self.assertEqual(
                page.locator("article.content-card:not([hidden])").count(),
                1,
            )
            self.assertEqual(
                page.locator("#result-count").inner_text(),
                "1 içerik gösteriliyor.",
            )

            search.fill("AçıklamaYalnızca-20261229")
            self.assertEqual(
                page.locator("article.content-card:not([hidden])").count(),
                0,
            )
            search.fill("BilgiYalnızca-20261229")
            self.assertEqual(
                page.locator("article.content-card:not([hidden])").count(),
                0,
            )

            page.locator(".search-toggle").click()
            page.wait_for_selector("#nav-search-results .nav-search-result")
            self.assertEqual(len(api_requests), 1)
        finally:
            page.close()

    def test_nav_search_matches_only_titles_with_turkish_casefolding(self):
        page = self.open_page("/")
        try:
            page.locator(".search-toggle").click()
            page.wait_for_selector("#nav-search-results .nav-search-result")
            nav_search = page.locator("#nav-content-search")

            nav_search.fill("   İÇERİK eşleşme QA   ")
            self.assertEqual(
                page.locator("#nav-search-results .nav-search-result").count(),
                1,
            )

            nav_search.fill("AçıklamaYalnızca-20261229")
            self.assertEqual(
                page.locator("#nav-search-results .nav-search-result").count(),
                0,
            )
            nav_search.fill("BilgiYalnızca-20261229")
            self.assertEqual(
                page.locator("#nav-search-results .nav-search-result").count(),
                0,
            )

            nav_search.fill("   ")
            self.assertEqual(
                page.locator("#nav-search-results .nav-search-result").count(),
                2,
            )
        finally:
            page.close()

    def test_t2_search_ignores_case_and_outer_whitespace(self):
        page = self.open_page("/icerikler")
        try:
            page.locator("#content-search").fill(
                "   İÇERİK EŞLEŞME QA: TESTARAMA-20261229   "
            )
            self.assertEqual(
                page.locator("article.content-card:not([hidden])").count(),
                1,
            )
            self.assertEqual(
                page.locator("#result-count").inner_text(),
                "1 içerik gösteriliyor.",
            )
        finally:
            page.close()

    def test_t3_unmatched_search_shows_empty_state_and_zero_count(self):
        page = self.open_page("/icerikler")
        try:
            page.locator("#content-search").fill("KesinlikleEşleşmeyen-20261229")
            self.assertEqual(
                page.locator("article.content-card:not([hidden])").count(),
                0,
            )
            self.assertTrue(page.locator("#no-search-results").is_visible())
            self.assertEqual(
                page.locator("#result-count").inner_text(),
                "0 içerik gösteriliyor.",
            )
        finally:
            page.close()

    def test_t4_clear_and_whitespace_restore_all_contents(self):
        page = self.open_page("/icerikler")
        try:
            cards = page.locator("article.content-card")
            self.assertEqual(cards.count(), len(FIXTURE_CONTENTS))

            search = page.locator("#content-search")
            search.fill("İçerik Eşleşme QA")
            page.locator("#clear-search").click()
            self.assertEqual(search.input_value(), "")
            self.assertEqual(
                page.locator("article.content-card:not([hidden])").count(),
                len(FIXTURE_CONTENTS),
            )
            self.assertFalse(page.locator("#no-search-results").is_visible())

            search.fill("   ")
            self.assertEqual(
                page.locator("article.content-card:not([hidden])").count(),
                len(FIXTURE_CONTENTS),
            )
            self.assertEqual(
                page.locator("#result-count").inner_text(),
                f"{len(FIXTURE_CONTENTS)} içerik gösteriliyor.",
            )
        finally:
            page.close()

    def test_t5_primary_navigation_links_open_their_pages(self):
        page = self.open_page("/")
        try:
            for label, expected_path in (
                ("Ana Sayfa", "/"),
                ("Öğrenme Merkezi", "/icerikler"),
                ("İçerik Oluştur", "/ekle"),
                ("Hakkımızda", "/hakkinda"),
            ):
                with self.subTest(label=label):
                    page.locator("#site-navigation").get_by_role(
                        "link", name=label, exact=True
                    ).click()
                    self.assertEqual(
                        page.evaluate("window.location.pathname"),
                        expected_path,
                    )
        finally:
            page.close()

    def test_t6_mobile_width_and_keyboard_navigation(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        try:
            for path in ("/", "/icerikler", "/ekle", "/hakkinda"):
                with self.subTest(path=path):
                    page.goto(f"{self.base_url}{path}", wait_until="networkidle")
                    widths = page.evaluate(
                        """() => ({
                            viewport: window.innerWidth,
                            document: document.documentElement.scrollWidth,
                            body: document.body.scrollWidth
                        })"""
                    )
                    self.assertEqual(widths["viewport"], 390)
                    self.assertLessEqual(widths["document"], 390, widths)
                    self.assertLessEqual(widths["body"], 390, widths)

            page.goto(f"{self.base_url}/", wait_until="networkidle")
            menu_toggle = page.locator(".menu-toggle")
            menu_toggle.focus()
            page.keyboard.press("Enter")
            self.assertEqual(menu_toggle.get_attribute("aria-expanded"), "true")
            self.assertTrue(
                page.locator("#site-navigation").evaluate(
                    "element => element.classList.contains('is-open')"
                )
            )
            page.keyboard.press("Escape")
            self.assertEqual(menu_toggle.get_attribute("aria-expanded"), "false")
            self.assertTrue(menu_toggle.evaluate(
                "element => document.activeElement === element"
            ))

            page.goto(f"{self.base_url}/ekle", wait_until="networkidle")
            page.locator("#title").focus()
            page.keyboard.press("Tab")
            self.assertEqual(
                page.evaluate("document.activeElement.id"),
                "description",
            )
            self.assertTrue(
                page.evaluate("document.activeElement.matches(':focus-visible')")
            )
        finally:
            page.close()

    def test_t7_content_is_added_and_survives_page_reload(self):
        title = "T7 Kalıcılık İçeriği 2026-12-29"
        page = self.open_page("/ekle")
        try:
            page.locator("#title").fill(title)
            page.locator("#description").fill("T7 açıklama metni")
            page.locator("#info").fill("T7 bilgi metni")
            page.get_by_role("button", name="İçeriği kaydet").click()
            self.assertIn(
                "İçerik başarıyla kaydedildi.",
                page.locator("#form-success").inner_text(),
            )

            page.goto(f"{self.base_url}/icerikler", wait_until="networkidle")
            self.assertEqual(page.locator("h2").filter(has_text=title).count(), 1)
            page.reload(wait_until="networkidle")
            self.assertEqual(page.locator("h2").filter(has_text=title).count(), 1)
        finally:
            page.close()

    def test_t8_content_survives_a_fresh_server_restart(self):
        title = "T8 Sunucu Yeniden Başlatma 2026-12-29"
        response = self.app.test_client().post(
            "/api/icerikler",
            json={
                "title": title,
                "description": "T8 açıklama metni",
                "info": "T8 bilgi metni",
            },
        )
        self.assertEqual(response.status_code, 201)

        old_port = self.server.server_port
        self.server.shutdown()
        self.server_thread.join(timeout=5)
        self.server.server_close()

        self.app = create_app(self.app_config)
        self.server = make_server("127.0.0.1", old_port, self.app, threaded=True)
        self.server_thread = threading.Thread(
            target=self.server.serve_forever,
            daemon=True,
        )
        self.server_thread.start()

        with urlopen(f"{self.base_url}/api/icerikler", timeout=5) as result:
            contents = json.load(result)
        self.assertIn(title, {content["title"] for content in contents})

    def test_t9_blank_title_is_rejected_by_api_and_form(self):
        client = self.app.test_client()
        initial_count = len(client.get("/api/icerikler").get_json())
        api_response = client.post(
            "/api/icerikler",
            json={
                "title": "   ",
                "description": "Geçerli açıklama",
                "info": "Geçerli bilgi",
            },
        )
        self.assertEqual(api_response.status_code, 400)
        self.assertEqual(
            api_response.get_json()["error"],
            "Başlık alanı boş bırakılamaz.",
        )

        form_response = client.post(
            "/ekle",
            data={
                "title": "   ",
                "description": "Geçerli açıklama",
                "info": "Geçerli bilgi",
            },
        )
        self.assertEqual(form_response.status_code, 400)
        self.assertIn(
            "Başlık alanı boş bırakılamaz.",
            form_response.get_data(as_text=True),
        )
        self.assertEqual(len(client.get("/api/icerikler").get_json()), initial_count)


if __name__ == "__main__":
    unittest.main()
