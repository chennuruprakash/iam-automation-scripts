import unittest
from triage import classify


class TestRouting(unittest.TestCase):
    def test_examples(self):
        cases = [
            ("SAML audience invalid for new app", "Federation"),
            ("OIDC callback mismatch", "Federation"),
            ("OTP code rejected again", "MFA"),
            ("LDAP certificate trust failed", "Directory"),
            ("SSPR recovery portal", "Password reset"),
            ("PAM role approval pending", "Privileged access"),
            ("PAM role and SAML audience", "Manual review"),
            ("Can you help?", "Manual review"),
            ("otp otp otp", "Manual review"),
            ("", "Manual review"),
        ]
        for summary, expected in cases:
            with self.subTest(summary=summary):
                self.assertEqual(classify(summary)["queue"], expected)

    def test_no_echo(self):
        self.assertNotIn("example.invalid", str(classify("otp code user@example.invalid")))
