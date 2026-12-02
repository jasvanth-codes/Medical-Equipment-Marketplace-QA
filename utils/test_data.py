import uuid

def unique_test_user():
    uid = uuid.uuid4().hex[:8]
    return {
        "name": f"QA Test User {uid}",
        "email": f"qa_test_{uid}@example.com",
        "password": "QaUser@12345",
    }

INVALID_EMAILS = ["plainaddress", "missing@domain", "@nouser.com", "user@.com"]
WEAK_PASSWORDS = ["123", "abc", "password"]
INVALID_SEARCH_QUERIES = ["zzzz_nonexistent_equipment_99999", "!@#$%^&*()", "   "]
