"""Offline multinomial Naive Bayes demonstration. Synthetic examples only."""
from collections import Counter
import json
from math import log
import re
import sys

TRAIN = {
    "Federation": ["saml assertion audience mismatch", "saml login invalid audience",
                   "oidc redirect mismatch", "oidc callback redirect invalid"],
    "MFA": ["otp expired code", "authenticator otp rejected",
            "totp clock drift", "authenticator code expired"],
    "Directory": ["ldap bind failed", "directory tls certificate trust",
                  "ldaps certificate rejected", "directory bind failed"],
    "Password reset": ["reset link expired", "sspr reset portal",
                       "password recovery link", "sspr portal unavailable"],
    "Privileged access": ["pam role denied", "privileged session denied",
                          "pam session approval", "privileged role approval"],
}
CHECKS = {
    "Federation": "Compare application registration and environment with the failing flow.",
    "MFA": "Identify the factor and compare issuance and verification times.",
    "Directory": "Determine whether failure precedes or follows the TLS handshake.",
    "Password reset": "Check the public reset URL and link lifetime without collecting tokens.",
    "Privileged access": "Compare effective role assignments against the approved access policy.",
}


def words(text):
    return re.findall(r"[a-z]+", text.lower())


COUNTS = {k: Counter(words(" ".join(v))) for k, v in TRAIN.items()}
VOCAB = set().union(*COUNTS.values())


def classify(text):
    # Equal class priors because the toy training corpus is balanced.
    terms = set(words(text)) & VOCAB
    scores = {}
    for queue, counts in COUNTS.items():
        denominator = sum(counts.values()) + len(VOCAB)
        scores[queue] = sum(log((counts[t] + 1) / denominator) for t in sorted(terms))
    first, second = sorted(scores, key=scores.get, reverse=True)[:2]
    competing = sum(len(terms.intersection(c)) >= 2 for c in COUNTS.values())
    if len(terms) < 2 or competing > 1 or scores[first] - scores[second] < log(2):
        return {"queue": "Manual review", "check": "Clarify symptoms and affected service."}
    return {"queue": first, "check": CHECKS[first]}


if __name__ == "__main__":
    print(json.dumps(classify(" ".join(sys.argv[1:])), indent=2))
