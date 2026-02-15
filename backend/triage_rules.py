def classify_triage(symptoms_text, vitals):
    symptoms = symptoms_text.lower()
    sys_bp = vitals.get("sys_bp", 120)
    spo2 = vitals.get("spo2", 98)
    hr = vitals.get("heart_rate", 72)

    # LEVEL 1 — IMMEDIATE (Life-threatening)
    if (
        "not breathing" in symptoms or
        "airway obstruction" in symptoms or
        "severe burn" in symptoms or
        "cardiac arrest" in symptoms or
        spo2 < 90 or
        sys_bp < 80
    ):
        return {
            "level": "Level 1",
            "risk": "HIGH",
            "priority": "P1-IMMEDIATE",
            "wait_time": "IMMEDIATE",
            "reason": "Life-threatening condition detected"
        }

    # LEVEL 2 — EMERGENCY (Could become life-threatening)
    if (
        "chest pain" in symptoms or
        "shortness of breath" in symptoms or
        "uncontrolled bleeding" in symptoms or
        sys_bp >= 180 or
        hr > 130
    ):
        return {
            "level": "Level 2",
            "risk": "HIGH",
            "priority": "P2-EMERGENCY",
            "wait_time": "IMMEDIATE",
            "reason": "Emergency condition requiring urgent care"
        }

    # LEVEL 3 — URGENT (Not life-threatening)
    if (
        "moderate pain" in symptoms or
        "vomiting" in symptoms or
        "dislocation" in symptoms
    ):
        return {
            "level": "Level 3",
            "risk": "MEDIUM",
            "priority": "P3-URGENT",
            "wait_time": "SHORT",
            "reason": "Urgent but stable condition"
        }

    # LEVEL 4 — SEMI-URGENT / NON-URGENT
    return {
        "level": "Level 4",
        "risk": "LOW",
        "priority": "P4-SEMI-URGENT",
        "wait_time": "LONG",
        "reason": "Non-life-threatening condition"
    }
