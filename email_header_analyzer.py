import argparse
import hashlib
import re
import sys
from email import policy
from email.parser import BytesParser
from pathlib import Path


KEYWORDS = ["urgent", "verify", "password", "account suspended"]


def get_result(authentication, name):
    match = re.search(rf"{name}=(pass|fail|softfail|none)", authentication, re.I)
    return match.group(1).upper() if match else "Not available"


def main():
    parser = argparse.ArgumentParser(description="Analyze an EML file")
    parser.add_argument("eml_file", nargs="?", default="sample_email.eml")
    parser.add_argument("-o", "--output-dir", default="email_output")
    args = parser.parse_args()

    eml_file = Path(args.eml_file)
    output_dir = Path(args.output_dir)
    if not eml_file.is_file():
        print(f"Error: EML file not found: {eml_file}", file=sys.stderr)
        return 1

    with eml_file.open("rb") as file:
        message = BytesParser(policy=policy.default).parse(file)

    output_dir.mkdir(exist_ok=True)
    body = ""
    attachments = []
    for part in message.walk():
        if part.is_multipart():
            continue
        data = part.get_payload(decode=True) or b""
        filename = part.get_filename()
        if filename:
            filename = Path(filename).name
            (output_dir / filename).write_bytes(data)
            attachments.append((filename, part.get_content_type(), len(data), hashlib.sha256(data).hexdigest()))
        elif part.get_content_type() in ("text/plain", "text/html"):
            body += part.get_content() + "\n"

    (output_dir / "body.txt").write_text(body, encoding="utf-8")
    received = message.get_all("Received", [])
    authentication = str(message.get("Authentication-Results", ""))
    ip_match = re.search(r"(?:\d{1,3}\.){3}\d{1,3}", str(received[-1])) if received else None
    links = list(dict.fromkeys(re.findall(r"https?://\S+", body)))
    found_keywords = [word for word in KEYWORDS if word.lower() in body.lower()]

    print("Email Analyzer Report\n=====================")
    for name in ("From", "To", "Subject", "Date", "Message-ID"):
        print(f"{name}: {message.get(name, 'N/A')}")
    print("\nOriginating IP:", ip_match.group() if ip_match else "N/A")
    print("\nReceived Headers:")
    for header in received or ["None"]:
        print(" -", header)
    print("\nAuthentication:")
    for name in ("SPF", "DKIM", "DMARC"):
        print(f"{name}: {get_result(authentication, name.lower())}")
    print("\nLinks Found:")
    for link in links or ["None"]:
        print(" -", link)
    print("\nAttachments:")
    for filename, mime, size, file_hash in attachments:
        print(f" - {filename} | MIME: {mime} | Size: {size} bytes | SHA256: {file_hash}")
    if not attachments:
        print(" None")
    print("\nSuspicious Keywords Found:", ", ".join(found_keywords) or "None")
    score = min(100, len(found_keywords) * 15 + len(links) * 20 + len(attachments) * 5)
    level = "HIGH RISK" if score >= 50 else "MEDIUM RISK" if score else "LOW RISK"
    print(f"Phishing/Malware Likelihood: {score}/100")
    print("Security Status:", level)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())