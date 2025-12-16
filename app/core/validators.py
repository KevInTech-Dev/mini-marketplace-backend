import re
from fastapi import HTTPException

def validate_password(password: str):
    if len(password) < 8:
        raise HTTPException(
            status_code=400,
            detail="Le mot de passe doit contenir au minimum 8 caractères"
        )
    if not re.search(r'[a-z]', password):
        raise HTTPException(
            status_code=400,
            detail="Le mot de passe doit contenir au moins une lettre minuscule"
        )
    if not re.search(r'[A-Z]', password):
        raise HTTPException(
            status_code=400,
            detail="Le mot de passe doit contenir au moins une lettre majuscule"
        )
    if not re.search(r'[0-9]', password):
        raise HTTPException(
            status_code=400,
            detail="Le mot de passe doit contenir au moins un chiffre"
        )
    if not re.search(r'[!@#$%^&*()_+\-=\[\]{};:\'",.<>?/\\|`~]', password):
        raise HTTPException(
            status_code=400,
            detail="Le mot de passe doit contenir au moins un caractère spécial"
        )

def validate_phone(phone: str):
    if not phone:
        raise HTTPException(status_code=400, detail="Numéro de téléphone vide")

    s = phone.strip()
    # Accept common separators and optional leading 00 or +
    # Normalize: replace leading 00 with +, remove spaces, dashes and parentheses
    s = re.sub(r"^00", "+", s)
    s = re.sub(r"[\s\-()]+", "", s)

    # After normalization, allow either digits only (local) or + followed by digits
    if s.startswith("+"):
        digits = s[1:]
        if not digits.isdigit():
            raise HTTPException(status_code=400, detail="Numéro de téléphone invalide (caractères trouvés)")
        if not (7 <= len(digits) <= 15):
            raise HTTPException(status_code=400, detail="Numéro international invalide (longueur)")
        return s
    else:
        if not s.isdigit():
            raise HTTPException(status_code=400, detail="Numéro de téléphone invalide (caractères trouvés)")
        if not (6 <= len(s) <= 15):
            raise HTTPException(status_code=400, detail="Numéro de téléphone invalide (longueur)")
        # Return normalized local number (no spaces). Frontend can add formatting.
        return s
