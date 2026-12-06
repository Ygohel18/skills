#!/usr/bin/env python3
"""Unit tests for the SEO/AEO/GEO HTML & URL auditor."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audit_seo_url import audit_html


class TestSEOAudit(unittest.TestCase):
    def test_valid_seo_aeo_page(self):
        html = """<!doctype html>
        <html>
        <head>
          <title>Acme API Docs — Fast Developer Platform</title>
          <meta name="description" content="Complete guide to Acme API authentication, endpoints, webhooks, and SDKs for modern engineering teams.">
          <link rel="canonical" href="https://acme.dev/docs">
          <meta property="og:title" content="Acme API Docs">
          <meta property="og:image" content="https://acme.dev/og.png">
          <script type="application/ld+json">{"@context":"https://schema.org","@type":"Article","headline":"Acme API Docs"}</script>
        </head>
        <body>
          <h1>Acme API Documentation</h1>
          <h2>Authentication</h2>
          <img src="/arch.png" alt="Acme architecture diagram">
        </body>
        </html>"""
        res = audit_html(html, "valid.html")
        self.assertEqual(res["issues"], [])
        self.assertEqual(res["jsonld_count"], 1)
        self.assertEqual(res["headings"]["h1"], 1)

    def test_detects_missing_seo_and_noindex(self):
        html = """<!doctype html>
        <html>
        <head>
          <meta name="robots" content="noindex, nofollow">
          <script type="application/ld+json">{bad json</script>
        </head>
        <body>
          <img src="/hero.png">
        </body>
        </html>"""
        res = audit_html(html, "broken.html")
        severities = {i["severity"] for i in res["issues"]}
        self.assertIn("P0", severities)
        self.assertIn("P1", severities)
        self.assertIn("P2", severities)
        self.assertEqual(res["images"]["missing_alt"], 1)


if __name__ == "__main__":
    unittest.main()
