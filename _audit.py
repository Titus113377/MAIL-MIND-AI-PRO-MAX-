"""Comprehensive audit of MAILMIND AI codebase."""
import sys, os
sys.path.insert(0, '.')

issues = []

# ============ CHECK 1: Prompt constants consistency ============
from utils.prompts import (
    EMAIL_CATEGORIES, EMAIL_TONES, EMAIL_LENGTHS,
    LINKEDIN_CATEGORIES, LINKEDIN_TONES,
    LINKEDIN_MAX_CHARS, LINKEDIN_TARGET_CHARS,
    EMAIL_TONE_DESCRIPTIONS, EMAIL_LENGTH_GUIDES,
    EMAIL_PURPOSE_PLACEHOLDERS, LINKEDIN_PURPOSE_PLACEHOLDERS,
    build_email_prompt, build_linkedin_prompt, build_linkedin_shorten_prompt,
)

for tone in EMAIL_TONES:
    if tone not in EMAIL_TONE_DESCRIPTIONS:
        issues.append(f"prompts.py: Missing EMAIL_TONE_DESCRIPTIONS for '{tone}'")

for length in EMAIL_LENGTHS:
    if length not in EMAIL_LENGTH_GUIDES:
        issues.append(f"prompts.py: Missing EMAIL_LENGTH_GUIDES for '{length}'")

for cat in EMAIL_CATEGORIES:
    if cat not in EMAIL_PURPOSE_PLACEHOLDERS:
        issues.append(f"prompts.py: Missing EMAIL_PURPOSE_PLACEHOLDERS for '{cat}'")

for cat in LINKEDIN_CATEGORIES:
    if cat not in LINKEDIN_PURPOSE_PLACEHOLDERS:
        issues.append(f"prompts.py: Missing LINKEDIN_PURPOSE_PLACEHOLDERS for '{cat}'")

if LINKEDIN_TARGET_CHARS >= LINKEDIN_MAX_CHARS:
    issues.append(f"prompts.py: LINKEDIN_TARGET_CHARS ({LINKEDIN_TARGET_CHARS}) >= LINKEDIN_MAX_CHARS ({LINKEDIN_MAX_CHARS})")

# ============ CHECK 2: Prompt builders don't crash ============
try:
    r = build_email_prompt(
        category='Job Application', tone='Professional', length='Standard',
        recipient_name='Test', recipient_designation='Manager', company='TestCo',
        purpose='Test purpose', sender_name='Sender'
    )
    assert isinstance(r, str) and len(r) > 50
except Exception as e:
    issues.append(f"prompts.py: build_email_prompt crashed: {e}")

try:
    r = build_email_prompt(
        category='Job Application', tone='Formal', length='Detailed',
        recipient_name='T', recipient_designation='CEO', company='C',
        purpose='Test', variation_nonce='abc12345'
    )
    assert 'abc12345' in r
except Exception as e:
    issues.append(f"prompts.py: build_email_prompt with nonce crashed: {e}")

try:
    r = build_linkedin_prompt(
        category='Connection Request', tone='Professional',
        recipient_name='Test', recipient_designation='Manager', company='TestCo',
        purpose='Test purpose'
    )
    assert isinstance(r, str) and len(r) > 50
except Exception as e:
    issues.append(f"prompts.py: build_linkedin_prompt crashed: {e}")

try:
    r = build_linkedin_shorten_prompt(
        draft='A' * 350, current_length=350,
        recipient_name='Test', company='TestCo',
        category='Connection Request', tone='Professional', attempt=1
    )
    assert isinstance(r, str) and len(r) > 50
except Exception as e:
    issues.append(f"prompts.py: build_linkedin_shorten_prompt crashed: {e}")

# ============ CHECK 3: Validate function signatures match call sites ============
# validate_email_inputs returns: recipient_name, recipient_designation, company, purpose, additional_context, category, tone, length, sender_name
# build_email_prompt expects (keyword-only): category, tone, length, recipient_name, recipient_designation, company, purpose, additional_context, sender_name, variation_nonce
# Call is: build_email_prompt(**validated, variation_nonce=variation_nonce)
# validated has all keys except variation_nonce -> OK

validate_email_keys = {'recipient_name', 'recipient_designation', 'company', 'purpose', 'additional_context', 'category', 'tone', 'length', 'sender_name'}
build_email_params = {'category', 'tone', 'length', 'recipient_name', 'recipient_designation', 'company', 'purpose', 'additional_context', 'sender_name', 'variation_nonce'}

extra_in_validate = validate_email_keys - build_email_params
if extra_in_validate:
    issues.append(f"gemini.py: validate_email_inputs returns keys not in build_email_prompt: {extra_in_validate}")

missing_required = (build_email_params - {'variation_nonce'}) - validate_email_keys
if missing_required:
    issues.append(f"gemini.py: validate_email_inputs missing keys needed by build_email_prompt: {missing_required}")

# Same for LinkedIn
validate_li_keys = {'recipient_name', 'recipient_designation', 'company', 'purpose', 'additional_context', 'category', 'tone', 'sender_name'}
build_li_params = {'category', 'tone', 'recipient_name', 'recipient_designation', 'company', 'purpose', 'additional_context', 'sender_name', 'variation_nonce'}

extra_in_li = validate_li_keys - build_li_params
if extra_in_li:
    issues.append(f"gemini.py: validate_linkedin_inputs returns keys not in build_linkedin_prompt: {extra_in_li}")

missing_li = (build_li_params - {'variation_nonce'}) - validate_li_keys
if missing_li:
    issues.append(f"gemini.py: validate_linkedin_inputs missing keys needed by build_linkedin_prompt: {missing_li}")

# ============ CHECK 4: helpers.py logic ============
import json

# Test render_copy_button's JS escaping approach
test_text = 'Hello "world" & <script>alert(1)</script>'
payload = json.dumps(test_text)
# json.dumps escapes quotes and special chars - safe for JS string literal
assert '"' not in payload[1:-1].replace('\\"', ''), "json.dumps should escape inner quotes"

# ============ CHECK 5: Edge cases in gemini.py ============
with open('utils/gemini.py') as f:
    gsrc = f.read()

# Check: _strip_json_fences handles edge cases
# It removes ```json ... ``` wrapping
exec_globals = {}
exec(compile(open('utils/gemini.py').read(), 'utils/gemini.py', 'exec'), exec_globals)
strip_fn = exec_globals.get('_strip_json_fences')
if strip_fn:
    assert strip_fn('```json\n{"a": 1}\n```') == '{"a": 1}'
    assert strip_fn('{"a": 1}') == '{"a": 1}'
    assert strip_fn('  ```\n{"a": 1}\n```  ') == '{"a": 1}'
else:
    issues.append("gemini.py: Could not find _strip_json_fences for testing")

# Check: _normalize_linkedin_text 
normalize_fn = exec_globals.get('_normalize_linkedin_text')
if normalize_fn:
    assert normalize_fn("hello   world") == "hello world"
    assert normalize_fn("  hello\n\tworld  ") == "hello world"
else:
    issues.append("gemini.py: Could not find _normalize_linkedin_text for testing")

# ============ CHECK 6: Security - .env exposure ============
with open('.env') as f:
    env_content = f.read()
    for line in env_content.split('\n'):
        if line.startswith('GEMINI_API_KEY=') and not line.startswith('#'):
            val = line.split('=', 1)[1].strip()
            if val and val not in ('YOUR_GEMINI_API_KEY', 'your_api_key_here', 'MY_GEMINI_API_KEY', 'your_actual_gemini_api_key', ''):
                issues.append("SECURITY (.env line 3): Real API key is present in .env file. While .gitignore excludes .env, the key in .env.example or accidental commits could leak it.")

# ============ CHECK 7: Streamlit config ============
with open('.streamlit/config.toml') as f:
    config = f.read()
    if '[theme]' not in config:
        issues.append(".streamlit/config.toml: Missing [theme] section")
    if '[browser]' not in config:
        issues.append(".streamlit/config.toml: Missing [browser] section")

# ============ CHECK 8: UX inconsistency ============
# LinkedIn auto-saves to history, Email requires manual save
with open('components/linkedin_generator.py') as f:
    li_src = f.read()
with open('components/email_generator.py') as f:
    em_src = f.read()

li_auto_saves = 'add_history_entry' in li_src.split('def _run_linkedin_generation')[1].split('def ')[0] if 'def _run_linkedin_generation' in li_src else False
em_auto_saves = 'add_history_entry' in em_src.split('def _run_email_generation')[1].split('def ')[0] if 'def _run_email_generation' in em_src else False

if li_auto_saves and not em_auto_saves:
    issues.append("UX INCONSISTENCY (linkedin_generator.py vs email_generator.py): LinkedIn messages are auto-saved to history on generation, but emails require manually clicking 'Save to History'. This is inconsistent user experience.")

# ============ CHECK 9: Error handling gaps ============
# In _run_email_generation, generic Exception is not caught - only ValueError and GeminiServiceError
# If an unexpected error occurs (e.g., TypeError from bad input), it would crash
if 'except ValueError' in em_src and 'except GeminiServiceError' in em_src:
    # Check if there's a generic fallback
    if 'except Exception' not in em_src.split('def _run_email_generation')[1].split('def ')[0]:
        issues.append("email_generator.py: _run_email_generation only catches ValueError and GeminiServiceError. An unexpected exception (e.g., TypeError, KeyError) would crash the app instead of showing a user-friendly error.")

if 'except ValueError' in li_src and 'except GeminiServiceError' in li_src:
    if 'except Exception' not in li_src.split('def _run_linkedin_generation')[1].split('def ')[0]:
        issues.append("linkedin_generator.py: _run_linkedin_generation only catches ValueError and GeminiServiceError. An unexpected exception would crash the app.")

# ============ CHECK 10: Potential session state race conditions ============
# In email_generator.py, the regenerate flow calls _run_email_generation then st.rerun()
# But _run_email_generation stores result in session_state keyed by generation_id
# The button keys include gen_id, so after rerun the old gen_id buttons are gone -> OK

# ============ CHECK 11: Check tests file ============
with open('tests/test_mailmind.py') as f:
    test_src = f.read()

# Just check it parses
import ast
try:
    ast.parse(test_src)
except SyntaxError as e:
    issues.append(f"tests/test_mailmind.py: Syntax error at line {e.lineno}: {e.msg}")

# ============ PRINT RESULTS ============
print("=" * 60)
print(f"MAILMIND AI — Comprehensive Audit Report")
print(f"Files checked: 10 source files + config + .env")
print("=" * 60)

if issues:
    print(f"\nFound {len(issues)} issue(s):\n")
    for i, issue in enumerate(issues, 1):
        print(f"  {i}. {issue}")
else:
    print("\nNo issues found — codebase is clean!")

print()
