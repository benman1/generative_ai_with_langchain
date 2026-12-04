"""L26 (repo only): mask PII in a trace payload before it leaves the process."""

from langsmith.anonymizer import create_anonymizer, create_secret_anonymizer

email = create_anonymizer([{"pattern": r"[\w.+-]+@[\w-]+\.[\w.]+", "replace": "<email>"}])
payload = {"messages": [{"role": "user", "content": "mail ana@example.com"}]}
print(email(payload))
print(create_secret_anonymizer()("key sk-proj-abcdefghijklmnopqrstuvwxyz0123456789"))
