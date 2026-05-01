"""
corpus_builder.py
Generates the synthetic support corpus for HackerRank, Anthropic, and Visa.
Run once: python corpus_builder.py
"""
import os, json

CORPUS = {
    "hackerrank": {
        "account_access.txt": """
HackerRank Account Access & Login Issues

If you cannot log in to your HackerRank account, follow these steps:

1. Password Reset: Visit https://www.hackerrank.com/forgot_password and enter your registered email. You will receive a reset link within 5 minutes.

2. Account Locked: Accounts are temporarily locked after 5 failed login attempts. Wait 30 minutes before retrying or use the password reset flow.

3. SSO / Company Login: If your organization uses SSO, contact your HR or IT admin. HackerRank does not control SSO configurations on the company side.

4. Email Not Recognized: If your email is not found, you may have registered with a different email address or via a social login (Google/LinkedIn/GitHub).

5. Two-Factor Authentication (2FA): If you lost access to your 2FA device, go to Settings > Security > Disable 2FA and follow the verification steps.

6. Account Suspension: If your account was suspended for policy violations, you will receive an email notification. Appeals can be submitted via the support form.

7. Google / GitHub Login: If you signed up via Google or GitHub, use the corresponding social login button on the login page. You cannot set a password for social-auth accounts without first linking an email.

Contact support at support@hackerrank.com if none of the above resolves your issue.
""",
        "assessments.txt": """
HackerRank Assessments & Coding Tests — Common Issues

Test Not Loading:
- Clear browser cache and cookies.
- Use a supported browser: Chrome 90+, Firefox 88+, Edge 90+.
- Disable browser extensions, especially ad-blockers.
- Ensure your internet connection is stable (minimum 5 Mbps).

Wrong Answer / Compilation Error:
- Read the problem statement carefully including edge cases.
- Check for trailing whitespace or extra newlines in output.
- Verify you are using the correct language version specified in the test.
- Use the custom input/output feature to debug locally before submitting.

Test Time Expiry:
- Assessments have strict time limits. Once started, the timer cannot be paused.
- If you experienced a technical disruption (power outage, browser crash), contact the recruiter immediately with evidence (screenshots, timestamps).
- HackerRank support cannot extend test timers; only the recruiter/company can do so.

Proctoring & Camera Issues:
- HackerRank Proctoring requires camera and microphone access. Grant permissions when prompted.
- Ensure your face is clearly visible and well-lit during the entire session.
- Do not open other browser tabs or applications during the test — this triggers plagiarism flags.
- Multiple submission attempts from different accounts may result in disqualification.

Plagiarism Policy:
- All submissions are scanned for code similarity.
- If flagged, the recruiter is notified. HackerRank does not directly penalize candidates; the hiring company makes the final decision.
- Do not copy code from the internet during timed assessments.

Submitting After the Deadline:
- Late submissions are not accepted. The system closes the test automatically at the deadline.
- Contact the recruiter if you believe there was a technical issue preventing submission.
""",
        "billing_subscriptions.txt": """
HackerRank Billing & Subscription Plans

HackerRank for Developers (Free Plan):
- Access to practice problems, contests, and leaderboards at no cost.
- No credit card required.

HackerRank for Work (Recruiter Plans):
- Teams and Enterprise plans are billed annually or monthly.
- Invoices are sent to the billing email on file.
- Plan details and seat counts are managed by the account admin.

Billing Issues:
- If you were charged incorrectly, contact billing@hackerrank.com with your invoice number.
- Refund requests are evaluated on a case-by-case basis and processed within 7-10 business days.
- Subscription cancellations must be made before the next renewal date to avoid being charged.

Upgrading / Downgrading:
- Plan upgrades take effect immediately.
- Downgrades take effect at the end of the current billing period.
- Seats cannot be partially refunded mid-cycle.

Tax and Invoices:
- HackerRank is registered for GST/VAT in applicable regions.
- Request a custom invoice or PO-based billing through your account manager.
""",
        "interview_platform.txt": """
HackerRank Interview Platform (CodePair & Video)

Starting an Interview Session:
- Interviewers can create a session from the Interviews tab on the dashboard.
- Share the unique link with the candidate. No account is required for candidates.
- The collaborative code editor supports 40+ programming languages.

Technical Issues During Interview:
- If the code editor freezes, refresh the page — your code is auto-saved every 30 seconds.
- Video/audio issues: ensure camera and microphone permissions are granted in browser settings.
- If a candidate cannot join, resend the invite link and verify there are no firewall restrictions (ports 80, 443, 3478 must be open).

Recording Interviews:
- Session recording is available on Team and Enterprise plans.
- Recordings are stored for 90 days and can be downloaded by the interviewer.

Candidate Feedback:
- Interviewers can add notes, ratings, and scorecards after the session.
- Candidates are NOT notified of their scores through HackerRank.
""",
        "plagiarism_policy.txt": """
HackerRank Plagiarism Detection Policy

HackerRank uses automated plagiarism detection on all assessment submissions. The system compares code similarity across all candidates taking the same assessment globally.

What Triggers a Flag:
- High code similarity between two or more candidates.
- Using code snippets copied from external sources during a timed test.
- Submitting solutions that match known open-source solutions for the same problem.

What Happens When Flagged:
- The recruiter or hiring company is notified with a similarity report.
- HackerRank does NOT directly disqualify or penalize candidates — this is the hiring company's decision.
- Candidates are not notified by HackerRank when their submission is flagged.

Appealing a Plagiarism Decision:
- Appeals must be directed to the hiring company, not HackerRank.
- If you believe there is a technical error in the detection system, contact HackerRank support with your submission ID.

Practice Problems vs. Assessments:
- Practice problem solutions are visible in editorial/discussion sections — these are for learning.
- Do not use practice editorials during live timed assessments.
""",
    },

    "anthropic": {
        "api_access.txt": """
Anthropic Claude API — Access & Authentication

Getting an API Key:
- Sign up at https://console.anthropic.com
- Navigate to Account Settings > API Keys > Create Key.
- API keys are shown only once at creation. Store them securely.
- Do not share API keys publicly or commit them to version control.

API Key Rotation:
- If you suspect your key is compromised, immediately go to the console and revoke it, then generate a new one.
- There is no automatic rotation. You must manually rotate keys.

Rate Limits:
- Rate limits vary by tier (Free, Build, Scale, Custom Enterprise).
- Limits are measured in Requests Per Minute (RPM) and Tokens Per Minute (TPM).
- If you hit a rate limit, the API returns HTTP 429. Implement exponential backoff.
- To increase rate limits, upgrade your plan or contact sales@anthropic.com for Enterprise.

Authentication:
- Include your API key in every request header: x-api-key: YOUR_API_KEY
- Also set: anthropic-version: 2023-06-01
- Requests without a valid API key return HTTP 401.

Account Tiers:
- Free Tier: limited RPM and TPM, access to Claude Haiku.
- Build Tier: increased limits, access to Sonnet and Opus.
- Scale Tier: high limits for production workloads.
- Enterprise: custom limits, SLA, dedicated support.
""",
        "billing_usage.txt": """
Anthropic Claude API — Billing & Usage

How Billing Works:
- Claude API is billed per token (input tokens + output tokens).
- Pricing varies by model: Haiku < Sonnet < Opus.
- Usage is measured in millions of tokens (MTok).
- Billing is postpaid — you are charged at the end of the billing cycle.

Viewing Usage:
- Log in to https://console.anthropic.com and go to Usage.
- Filter by date range, API key, or model to inspect costs.

Setting Spend Limits:
- Go to Settings > Billing > Spend Limits.
- Set a monthly maximum spend cap to prevent unexpected charges.
- When the cap is reached, API calls return HTTP 429 with a billing error.

Payment Methods:
- Credit cards are accepted (Visa, Mastercard, Amex).
- Enterprise customers can arrange wire transfer / PO-based billing.

Invoices and Receipts:
- Invoices are automatically emailed to the billing email address.
- Download past invoices from Settings > Billing > Invoice History.

Refund Policy:
- Anthropic generally does not issue refunds for API usage.
- If you believe there is a billing error (e.g., tokens billed that were not consumed), contact support@anthropic.com with your usage report.

Free Credits:
- New accounts may receive promotional credits.
- Credits expire as specified in the promotion terms and are non-transferable.
""",
        "models_capabilities.txt": """
Anthropic Claude Models — Overview & Capabilities

Available Models (as of 2025):
- claude-haiku-4-5: Fastest and most affordable. Best for simple classification, data extraction, lightweight tasks.
- claude-sonnet-4-6: Balanced speed and intelligence. Best for most production workloads.
- claude-opus-4-6: Most intelligent. Best for complex reasoning, research, and long-context tasks.

Context Window:
- All current Claude models support up to 200,000 tokens of context.
- This allows processing of very long documents, entire codebases, or multi-turn conversations.

Multimodal Support:
- Claude can process images (JPEG, PNG, GIF, WebP) alongside text.
- Pass images as base64-encoded data in the messages array.
- PDFs can also be passed as document blocks.

Streaming:
- Use stream=True in API requests to receive responses as server-sent events.
- Reduces time-to-first-token for user-facing applications.

Tool Use / Function Calling:
- Claude supports tool use (function calling) to connect to external APIs or databases.
- Define tools in the tools parameter with name, description, and input_schema.

System Prompts:
- Use the system parameter to give Claude a persona, instructions, or constraints.
- System prompts do not count toward the conversation turn limit.

Safety & Refusals:
- Claude is trained with Constitutional AI and RLHF to refuse harmful requests.
- If Claude refuses a request, review Anthropic's usage policy at https://www.anthropic.com/usage-policy
""",
        "safety_policy.txt": """
Anthropic Claude — Safety, Usage Policy & Content Guidelines

Acceptable Use:
- Claude is designed to be helpful, harmless, and honest.
- Permitted uses include: coding assistance, writing, analysis, research, customer service automation.

Prohibited Uses:
- Generating content that sexualizes minors.
- Creating malware, cyberweapons, or instructions for mass-harm weapons.
- Coordinating disinformation campaigns.
- Violating individual privacy through unlawful surveillance.
- Any use that violates applicable laws.

Content Filters:
- Claude includes built-in safety filters. These cannot be fully disabled via API.
- Enterprise customers can adjust certain safety thresholds through System Prompts within policy limits.

Reporting Violations:
- To report misuse of Claude, email safety@anthropic.com.
- Anthropic investigates reports and may suspend accounts found in violation.

Data Privacy:
- API inputs and outputs are not used to train Claude models by default.
- Enterprise customers can sign a DPA (Data Processing Agreement).
- Anthropic complies with GDPR, CCPA, and other applicable privacy regulations.

Availability & Uptime:
- Check https://status.anthropic.com for real-time API status.
- Anthropic targets 99.9% uptime SLA for Enterprise customers.
""",
        "enterprise_support.txt": """
Anthropic Claude — Enterprise Features & Support

Enterprise Plan Includes:
- Custom rate limits tailored to workload.
- Dedicated Slack or email support channel.
- SLA with guaranteed response times.
- SSO (Single Sign-On) integration.
- Audit logs for compliance.
- Priority access to new model releases.
- Volume-based pricing discounts.

Setting Up Enterprise:
- Contact sales@anthropic.com or book a demo at https://www.anthropic.com/enterprise.
- Enterprise onboarding typically takes 5-10 business days.

Audit Logs:
- Enterprise customers can export API call logs for compliance and security audits.
- Logs include: timestamp, model, token counts, API key used (masked).

SSO Setup:
- Supported identity providers: Okta, Azure AD, Google Workspace.
- Configuration guide available in the console under Settings > SSO.

Data Residency:
- US-based data processing by default.
- EU data residency available for Enterprise customers — contact your account manager.
""",
    },

    "visa": {
        "card_issues.txt": """
Visa Card Issues — Declined Transactions & Blocked Cards

Why Your Card May Be Declined:
1. Insufficient funds or credit limit exceeded.
2. Card flagged for suspicious activity by your issuing bank.
3. Incorrect PIN entered 3+ times (card may be blocked at ATM).
4. International transaction restrictions (contact your bank to enable).
5. Merchant does not accept Visa (rare, but possible).
6. Card is expired — check the expiry date on the front.
7. The billing address entered online does not match your bank's records (AVS mismatch).

What to Do:
- Contact your issuing bank (the bank that gave you the card) immediately.
- Visa does not directly manage individual cardholder accounts — only your bank can unblock your card.
- The customer service number is on the back of your card or your bank's website.

Contactless Payment Issues:
- Ensure the terminal has the contactless symbol (Wi-Fi icon).
- Tap the card firmly — hold for 1-2 seconds.
- Some banks require contactless to be activated via their app or by making a chip payment first.
- Contactless limits vary by country and bank.

ATM Issues:
- If your card is retained by an ATM, contact your bank immediately.
- Visa's global ATM locator: https://www.visa.com/atmlocator
""",
        "fraud_disputes.txt": """
Visa Fraud & Unauthorized Transactions — Dispute Process

Reporting Unauthorized Transactions:
- Immediately call the number on the back of your Visa card.
- Your issuing bank, not Visa directly, handles disputes.
- Lock or freeze your card immediately via your bank's app or by calling.
- File a dispute for any transaction you did not authorize.

Visa's Zero Liability Policy:
- Visa cardholders are protected by the Visa Zero Liability Policy.
- You are not responsible for unauthorized transactions reported promptly.
- This applies to card-present, card-not-present (online), and ATM transactions.
- Conditions: you must not have acted negligently or fraudulently.

Dispute Timeline:
- Provisional credit is typically applied within 5 business days of filing.
- Investigation takes up to 45 days (90 days for international/point-of-sale disputes).
- You will be notified of the outcome by your bank.

Lost or Stolen Card:
- Report immediately to your issuing bank.
- Visa Emergency Card Replacement: available in over 200 countries.
- Call Visa Global Customer Assistance: +1-800-847-2911 (US) or the local Visa assistance number.
- Emergency cash disbursement is also available.

Card Skimming / Data Breach:
- If you suspect your card data was compromised at a merchant or ATM, report to your bank.
- Banks may proactively reissue cards when breaches are detected.
- Monitor your statement regularly at visaonline.com or your bank's app.
""",
        "payments_international.txt": """
Visa International Payments & Foreign Transactions

Using Visa Abroad:
- Visa is accepted at over 80 million merchant locations in 200+ countries.
- Inform your bank before traveling to prevent fraud blocks on international use.
- Some banks let you set travel notifications via their mobile app.

Foreign Transaction Fees:
- Visa charges a 1% currency conversion fee on international transactions.
- Your bank may add an additional foreign transaction fee (typically 1-3%).
- Some Visa cards (e.g., Visa Signature, certain travel cards) waive these fees.
- Check your cardholder agreement for your specific fee structure.

Currency Conversion:
- Visa uses its own exchange rate, updated daily.
- At some merchants, you may be offered Dynamic Currency Conversion (DCC) — converting the bill to your home currency at the point of sale. This often has worse rates; choose to pay in local currency when possible.

Cross-Border E-Commerce:
- Online purchases in a foreign currency are processed at Visa's exchange rate on the settlement date.
- 3D Secure (Verified by Visa) may be required for high-value international purchases.

Visa Secure (Verified by Visa / 3D Secure):
- An additional authentication step for online purchases.
- You may receive an OTP or be redirected to your bank's authentication page.
- If 3D Secure fails, contact your bank — do not retry more than 3 times to avoid a fraud lock.
""",
        "chargeback_refunds.txt": """
Visa Chargebacks & Refunds

Requesting a Refund from a Merchant:
- First attempt to resolve directly with the merchant (refund policies vary).
- Keep receipts and correspondence as evidence.
- Merchants typically process refunds within 5-10 business days.

Filing a Chargeback with Your Bank:
- If the merchant refuses or does not respond within a reasonable time, contact your issuing bank.
- Common valid chargeback reasons: item not received, item significantly not as described, duplicate charge, unauthorized transaction.
- Provide evidence: order confirmation, tracking info, merchant communication.

Chargeback Process:
1. Cardholder files dispute with issuing bank.
2. Bank issues provisional credit.
3. Merchant has opportunity to respond (rebuttal).
4. Visa arbitrates if needed.
5. Final decision communicated by issuing bank.

Chargeback Timelines:
- Generally must be filed within 60-120 days of the transaction date (check with your bank).
- Resolution takes 30-90 days depending on complexity.

Friendly Fraud Warning:
- Filing false chargebacks (disputing legitimate transactions) is considered fraud.
- Banks track chargeback history; excessive disputes may result in account closure.

Visa Purchase Protection:
- Some Visa Signature and Infinite cards include purchase protection.
- Covers eligible items against theft or damage for a limited time after purchase.
- File claims through your card's benefit administrator, not Visa directly.
""",
        "account_services.txt": """
Visa Cardholder Account Services

Managing Your Visa Card Account:
- Account management (balance, statements, limits) is handled by your issuing bank, not Visa directly.
- Contact your bank for: changing PIN, updating address, setting spending limits, adding authorized users.

Visa Online (visaonline.com):
- Create a free Visa Online account to view transaction history, manage alerts, and access offers.
- Login issues with Visa Online: use the Forgot Password link or contact Visa Online support.

Visa Offers & Rewards:
- Visa Offers provides discounts at partner merchants. Eligible cards vary by bank.
- Rewards points (if applicable) are managed by your issuing bank, not Visa.

Card Replacement:
- Standard replacement: 7-10 business days.
- Rush delivery available through your bank (fees may apply).
- Emergency card replacement available globally — contact Visa Global Assistance.

Travel Benefits (Visa Signature / Infinite):
- Concierge service, travel insurance, airport lounge access (varies by card).
- Contact your bank's benefits line or visit the Visa Benefits portal.

Visa Direct (Money Transfers):
- Visa Direct enables real-time money transfers to eligible Visa debit cards.
- Used by apps like PayPal, Zelle, and Venmo for instant payouts.
- If a Visa Direct transfer is delayed, check with the sending app.
""",
    }
}


def build_corpus(corpus_dir: str):
    for domain, files in CORPUS.items():
        domain_dir = os.path.join(corpus_dir, domain)
        os.makedirs(domain_dir, exist_ok=True)
        for fname, content in files.items():
            fpath = os.path.join(domain_dir, fname)
            with open(fpath, "w", encoding="utf-8") as f:
                f.write(content.strip())
    print(f"✅ Corpus built at {corpus_dir}")


if __name__ == "__main__":
    import sys
    corpus_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "corpus")
    build_corpus(corpus_dir)
