import sys
sys.path.append(r"C:\wamp64\www\gitHubRepository\KAUZA_FARM_Backend\Marketplace_Backend\backend")
from app.core.validators import validate_phone
from fastapi import HTTPException

tests = ["96796072","+22896796072","+228 96 79 60 72","00 228 96796072","96 79 60 72","+33123456789"]
for t in tests:
    try:
        res = validate_phone(t)
        print(repr(t), "-> OK ->", res)
    except HTTPException as e:
        print(repr(t), "-> HTTPException ->", e.detail)
    except Exception as e:
        print(repr(t), "-> Exception ->", str(e))
