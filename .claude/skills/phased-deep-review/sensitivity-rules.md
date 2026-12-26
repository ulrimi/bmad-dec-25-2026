# Sensitivity Rules for External Comments

Things that must NEVER appear in GitHub PR reviews, comments, or any output posted to cloud services.

---

## AWS Account IDs

Never include numeric account IDs. Use account names instead.

- OK: "the ai-production deployment"
- OK: "the production CDK stack"
- NOT OK: "account 610391711557"

**Why:** Account IDs aren't secrets in the AWS threat model, but they're sensitive identifiers that can be used to craft targeted IAM policies, enumerate resources, and are considered internal infrastructure information.

---

## Internal URLs

Never include:
- ALB DNS names
- Internal service URLs
- LocalStack endpoints
- Staging/dev environment URLs

Use descriptions instead: "the backend ALB endpoint", "the frontend origin URL."

---

## Secrets and Credentials

Never include:
- API keys, tokens, or passwords (even placeholder/example ones)
- Secret ARNs with full paths
- Okta client IDs or tenant URLs
- Database connection strings

---

## Customer Data / PII

Never include:
- Customer names, emails, phone numbers
- Loan amounts, APRs, or financial details
- Application IDs or deal identifiers

---

## How to Reference Sensitive Values in Comments

| Instead of... | Write... |
|---------------|----------|
| `610391711557` | "the ai-production account" |
| `http://ai-dec-Backe-abc123.us-west-2.elb.amazonaws.com` | "the backend ALB" |
| `arn:aws:secretsmanager:us-west-2:610391711557:secret:okta-oidc-config` | "the Okta secrets in Secrets Manager" |
| `PLACEHOLDER_CLIENT_ID` | "the Okta secret placeholder values" |

---

## Pre-Post Checklist

Before submitting any review to GitHub:

- [ ] No AWS account IDs (grep for 12-digit numbers)
- [ ] No internal URLs or DNS names
- [ ] No secret values or ARNs
- [ ] No customer data or PII
- [ ] No internal Slack channels, email addresses, or employee names (unless they're the PR author)
