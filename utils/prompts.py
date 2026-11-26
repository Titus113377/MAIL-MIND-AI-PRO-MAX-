"""Prompt templates, category definitions, and tone guides for MAILMIND AI."""

from __future__ import annotations

from typing import Final

EMAIL_CATEGORIES: Final[list[str]] = [
    "Job Application",
    "Internship Application",
    "Referral Request",
    "Meeting Request",
    "Follow-up Email",
    "Thank You Email",
    "Leave Request",
    "Permission Request",
    "Complaint Email",
    "Collaboration Request",
    "General Professional Email",
]

EMAIL_TONES: Final[list[str]] = [
    "Formal",
    "Professional",
    "Friendly",
    "Persuasive",
    "Respectful",
]

EMAIL_LENGTHS: Final[list[str]] = [
    "Short",
    "Standard",
    "Detailed",
]

LINKEDIN_CATEGORIES: Final[list[str]] = [
    "Connection Request",
    "Internship Inquiry",
    "Job Inquiry",
    "Referral Request",
    "Networking Message",
    "Thank You Message",
    "Follow-up Message",
    "Collaboration Request",
]

LINKEDIN_TONES: Final[list[str]] = [
    "Professional",
    "Formal",
    "Friendly",
    "Persuasive",
    "Respectful",
]

LINKEDIN_MAX_CHARS: Final[int] = 300
LINKEDIN_TARGET_CHARS: Final[int] = 275

EMAIL_TONE_DESCRIPTIONS: Final[dict[str, str]] = {
    "Formal": "Traditional, structured, and dignified correspondence with formal salutations and closings.",
    "Professional": "Clear, confident, polite, and direct business communication suited for modern organizations.",
    "Friendly": "Warm, approachable, and personable while remaining polished and respectful.",
    "Persuasive": "Compelling, value-focused framing that motivates a clear next step without pushiness.",
    "Respectful": "Courteous, considerate, and deferential wording appropriate for senior stakeholders or requests.",
}

EMAIL_LENGTH_GUIDES: Final[dict[str, str]] = {
    "Short": "Concise and scannable (roughly 80-130 words, 2 short paragraphs).",
    "Standard": "Well-balanced and complete (roughly 140-220 words, 2-3 clear paragraphs).",
    "Detailed": "Thorough and well-elaborated (roughly 230-340 words, 3-4 structured paragraphs) while staying crisp.",
}

EMAIL_PURPOSE_PLACEHOLDERS: Final[dict[str, str]] = {
    "Job Application": "e.g., Applying for the Software Engineer role (Req #4102); built full-stack Python & cloud projects; eager to contribute to your backend team.",
    "Internship Application": "e.g., Seeking a Summer 2027 Software Engineering internship; final-year CS student skilled in Python, APIs, and SQL; available May-August.",
    "Referral Request": "e.g., Interested in the Associate Product Engineer opening; attached resume; asking if you would consider referring me based on my portfolio.",
    "Meeting Request": "e.g., Requesting a 20-minute introductory call next week to discuss our upcoming research collaboration and project milestones.",
    "Follow-up Email": "e.g., Following up on my interview on Nov 18 for the Data Analyst position; reiterating strong interest and asking about next steps.",
    "Thank You Email": "e.g., Thanking you for today's thoughtful conversation on API architecture and mentoring culture; excited about the team's Q1 roadmap.",
    "Leave Request": "e.g., Requesting 3 days of medical/personal leave from Dec 10 to Dec 12; urgent deliverables have been handed over to a teammate.",
    "Permission Request": "e.g., Seeking permission to attend the regional AI symposium on Friday and represent our department's capstone project.",
    "Complaint Email": "e.g., Reporting a recurring billing discrepancy on invoice #INV-882 and requesting a corrected statement within five business days.",
    "Collaboration Request": "e.g., Proposing a joint technical workshop between our engineering club and your developer relations team next semester.",
    "General Professional Email": "e.g., Sharing an updated project brief and confirming the key deliverables ahead of Friday's stakeholder review.",
}

LINKEDIN_PURPOSE_PLACEHOLDERS: Final[dict[str, str]] = {
    "Connection Request": "e.g., Admired your recent talk on scalable Python systems; would love to connect and follow your engineering insights.",
    "Internship Inquiry": "e.g., CS undergrad exploring Summer 2027 backend internships at your company; would value connecting or hearing about upcoming openings.",
    "Job Inquiry": "e.g., Experienced Python developer interested in the Platform Engineer role on your team; would appreciate connecting briefly.",
    "Referral Request": "e.g., Applied/applying for the Junior Data Engineer role (#4102); would be grateful if you're open to a quick chat or referral.",
    "Networking Message": "e.g., Fellow alumnus working in applied AI; would love to connect and learn from your transition into product engineering.",
    "Thank You Message": "e.g., Thank you for sharing practical career advice during yesterday's panel; your insights on system design really stood out.",
    "Follow-up Message": "e.g., Following up on my earlier note regarding the product internship; happy to share my portfolio whenever convenient.",
    "Collaboration Request": "e.g., Organizing a student developer hackathon next month and would love to invite you as a guest mentor.",
}

BASE_SYSTEM_INSTRUCTION: Final[str] = (
    "You are MAILMIND AI, an expert executive and career communication assistant. "
    "Your role is to craft polished, authentic, human-sounding professional emails and concise LinkedIn messages.\n\n"
    "Strict rules you MUST follow:\n"
    "1. Tailor every draft precisely to the recipient's name, designation, organization, selected category, tone, and length.\n"
    "2. Incorporate every genuine user-provided purpose point and relevant additional context naturally.\n"
    "3. Write grammatically flawless, modern, clear prose. Avoid empty clichés, flattery, and buzzwords "
    '("synergy", "rockstar", "ninja", "thrilled beyond words", "dear sir/madam").\n'
    "4. NEVER fabricate or invent qualifications, degrees, GPAs, years of experience, past employers, metrics, "
    "referrals, or personal anecdotes not present in the user's input.\n"
    "5. Output valid JSON matching the requested schema only."
)


def build_email_prompt(
    *,
    category: str,
    tone: str,
    length: str,
    recipient_name: str,
    recipient_designation: str,
    company: str,
    purpose: str,
    additional_context: str = "",
    sender_name: str = "",
    variation_nonce: str | None = None,
) -> str:
    """Build a structured prompt for generating a professional email."""
    tone_detail = EMAIL_TONE_DESCRIPTIONS.get(tone, "Clear and professional.")
    length_detail = EMAIL_LENGTH_GUIDES.get(length, EMAIL_LENGTH_GUIDES["Standard"])
    sign_off_name = sender_name.strip() if sender_name.strip() else "[Your Name]"
    context_block = additional_context.strip() if additional_context.strip() else "None provided"
    variation_note = (
        f"\n- Regeneration Directive (ID {variation_nonce}): Use a fresh opening, "
        "distinct sentence flow, and new subject phrasing while preserving every factual detail."
        if variation_nonce
        else ""
    )

    return (
        "Draft a complete, ready-to-send professional email using the details below.\n\n"
        f"- Category: {category}\n"
        f"- Tone: {tone} ({tone_detail})\n"
        f"- Target Length: {length} ({length_detail})\n"
        f"- Recipient Name: {recipient_name}\n"
        f"- Recipient Designation: {recipient_designation}\n"
        f"- Company / Organization: {company}\n"
        f"- Sender Sign-off Name: {sign_off_name}\n"
        f"- Purpose of Email:\n{purpose}\n"
        f"- Additional Context:\n{context_block}"
        f"{variation_note}\n\n"
        "Requirements for the JSON output:\n"
        '1. "subject": A crisp, specific, professional subject line under 78 characters '
        "(no all-caps, no spammy punctuation).\n"
        '2. "body": The complete email body containing:\n'
        f"   - A natural, appropriate greeting addressed to {recipient_name}\n"
        "   - Well-structured paragraphs covering all purpose points without inventing facts\n"
        f'   - A polite, clear closing or next step suited to "{category}"\n'
        f'   - A professional sign-off using "{sign_off_name}"'
    )


def build_linkedin_prompt(
    *,
    category: str,
    tone: str,
    recipient_name: str,
    recipient_designation: str,
    company: str,
    purpose: str,
    additional_context: str = "",
    sender_name: str = "",
    variation_nonce: str | None = None,
) -> str:
    """Build a structured prompt for generating a <=300-character LinkedIn message."""
    tone_detail = EMAIL_TONE_DESCRIPTIONS.get(tone, "Clear and professional.")
    context_block = additional_context.strip() if additional_context.strip() else "None provided"
    sender_line = f"- Sender Name: {sender_name.strip()}\n" if sender_name.strip() else ""
    sign_off_hint = (
        f"Sign off briefly with {sender_name.strip()} if space allows."
        if sender_name.strip()
        else "Keep the closing natural and concise."
    )
    variation_note = (
        f"\n- Regeneration Directive (ID {variation_nonce}): Use a fresh opening and phrasing "
        "while preserving all factual points."
        if variation_nonce
        else ""
    )

    return (
        "Draft a personalized LinkedIn outreach message for the scenario below.\n\n"
        f"- Category: {category}\n"
        f"- Tone: {tone} ({tone_detail})\n"
        f"- Recipient Name: {recipient_name}\n"
        f"- Recipient Designation: {recipient_designation}\n"
        f"- Organization: {company}\n"
        f"{sender_line}"
        f"- Purpose:\n{purpose}\n"
        f"- Additional Context:\n{context_block}"
        f"{variation_note}\n\n"
        "CRITICAL LENGTH CONSTRAINT:\n"
        f"- LinkedIn messages/connection notes have a hard {LINKEDIN_MAX_CHARS}-character limit.\n"
        f"- Your entire \"message\" string MUST be {LINKEDIN_TARGET_CHARS} characters or fewer "
        f"(and NEVER over {LINKEDIN_MAX_CHARS} characters), counting every space and punctuation mark.\n"
        "- Do NOT include a subject line or markdown formatting.\n"
        f"- Address {recipient_name} naturally, state the core purpose cleanly without inventing details, "
        f"and {sign_off_hint}"
    )


def build_linkedin_shorten_prompt(
    *,
    draft: str,
    current_length: int,
    recipient_name: str,
    company: str,
    category: str,
    tone: str,
    sender_name: str = "",
    attempt: int = 1,
) -> str:
    """Build a prompt instructing Gemini to condense an over-limit LinkedIn draft."""
    target = max(230, LINKEDIN_TARGET_CHARS - (attempt - 1) * 15)
    sender_note = f' and keep brief sign-off "{sender_name.strip()}" if possible' if sender_name.strip() else ""
    return (
        f"Your previous LinkedIn message draft was {current_length} characters long, "
        f"which exceeds LinkedIn's strict {LINKEDIN_MAX_CHARS}-character ceiling.\n\n"
        f"Rewrite and tighten it so the final \"message\" is STRICTLY {target} characters or fewer "
        f"(and NEVER more than {LINKEDIN_MAX_CHARS} characters, counting all spaces and punctuation).\n"
        f"Preserve the recipient ({recipient_name}), organization ({company}), core intent ({category}), "
        f"and {tone} tone{sender_note}. Do not add or invent any new claims.\n\n"
        f'Original draft ({current_length} characters):\n"""\n{draft}\n"""'
    )
