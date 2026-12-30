"""Offline regression cases. No provider, network or credentials required."""
import unittest
from backend.services.routing import classify, priority, nearest
from backend.services.technician_guidance import retrieve


class RoutingTests(unittest.TestCase):
    def test_download_is_not_downtime(self):
        self.assertEqual(classify("Download guide")[0], "support")
        self.assertEqual(priority("How do I download a guide?", "support"), "low")

    def test_real_outage(self):
        self.assertEqual(priority("VPN is down", "networking"), "high")
        self.assertEqual(priority("The whole office lost VPN", "networking"), "critical")

    def test_setup(self):
        self.assertEqual(priority("How do I connect to VPN?", "networking"), "low")

    def test_security_beats_mail(self):
        self.assertEqual(classify("Suspicious link in outlook email")[0], "security")
        self.assertEqual(retrieve("Suspicious email about password reset").article_id, "KB-ESC-001")

    def test_case_based_routing(self):
        self.assertEqual(classify("Tunnel disconnects every minute")[0], "networking")
        self.assertIsNone(nearest("tunnel"))
        self.assertIsNone(nearest("tunnel disconnects paper tray"))

    def test_unknown(self):
        self.assertEqual(classify("What is happening?"), ("support", "Help Desk", []))
        self.assertEqual(retrieve("What is happening?").article_id, "KB-ESC-001")

    def test_citation(self):
        self.assertEqual(retrieve("VPN DNS").article_id, "KB-NET-001")
        self.assertEqual(retrieve("Forgot password").article_id, "KB-ACCESS-002")
