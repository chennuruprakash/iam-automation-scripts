# AI-assisted IAM ticket triage

**Independent demonstration** using 20 fictional ticket summaries. At work I helped deploy AI-assisted automation used by a support team. This exercise explores one possible support task independently. It contains no employer code, internal workflow, customer tickets or production metrics.

## Try it in under a minute

From this folder with Python 3.10 or later, run

```sh
python triage.py "OTP code rejected again"
python triage.py "PAM role and SAML audience"
python -m unittest -v
```

The first case suggests **MFA** and a check of issuance and verification times. The second case returns **Manual review** because two services have strong signals. A person makes the final decision. The script has no ticketing API connection and cannot assign, close or change a ticket.

## Design

1. Count words in four synthetic examples for each of five queues.
2. Score distinct known terms using multinomial Naive Bayes with additive smoothing and equal class priors.
3. Abstain for fewer than two known terms, multiple queues with two or more matches, or a top-to-runner-up likelihood ratio below two.
4. Look up a predefined diagnostic question for the suggested queue.

The classifier learns word frequencies. The diagnostic checks are authored separately. This simple model runs offline with the Python standard library.

## Evaluation and limitations

The test suite covers ten routing examples, including empty input, repeated words and mixed symptoms. A separate test checks that a sample address is absent from the result. These are regression checks, not an accuracy benchmark. The small English vocabulary misses unfamiliar wording and cannot reliably interpret negation. A suggestion can be wrong even when the score gap is large.

Use synthetic input only. Shell history may retain command arguments. For a larger evaluation, separate examples by incident, compare with a keyword baseline and report per-queue precision, the share sent to review and reviewer corrections. Keep the final routing decision with a human.
