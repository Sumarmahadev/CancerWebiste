"""Government scheme finder.

Rules are deliberately cautious: the app never tells anyone they are approved.
Re-check every source and update CHECKED_ON before relying on this.
Answers are used for one reply and are not saved.
"""
from rest_framework import serializers
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

CHECKED_ON = "2026-12-30"
LIKELY, CHECK = "likely", "check"

SCHEMES = {
    "vay_vandana": {
        "name": "Ayushman Vay Vandana (PM-JAY for age 70 and above)",
        "benefit": "Free treatment cover of up to ₹5 lakh a year, shared by the family members aged 70+.",
        "documents": ["Aadhaar (with e-KYC)"],
        "apply": "Use the Ayushman App or beneficiary.nha.gov.in. If you have CGHS or a similar government scheme, read the rules first: you must choose one.",
        "source": "https://www.nha.gov.in/img/resources/English_FAQs_related_to_the_benefits_for_senior_citizens.pdf",
    },
    "pmjay": {
        "name": "Ayushman Bharat PM-JAY",
        "benefit": "Cover of up to ₹5 lakh per family per year for eligible families.",
        "documents": ["Aadhaar", "Ration card"],
        "apply": "Check your family's name at beneficiary.nha.gov.in or ask at an empanelled hospital.",
        "source": "https://static.pib.gov.in/WriteReadData/specificdocs/documents/2023/mar/doc2023320173801.pdf",
    },
    "ab_ark": {
        "name": "Ayushman Bharat Arogya Karnataka",
        "benefit": "Karnataka's health scheme. Cover depends on your category, so confirm it officially.",
        "documents": ["Aadhaar", "Ration card"],
        "apply": "Ask the scheme help desk at a government hospital before treatment starts.",
        "source": "https://sast.karnataka.gov.in/sast/",
    },
    "hmcpf": {
        "name": "Health Minister's Cancer Patient Fund",
        "benefit": "One-time help of up to ₹15 lakh, paid to the treating government hospital or cancer centre.",
        "documents": ["Doctor's signed form, countersigned by the Medical Superintendent", "Income certificate", "Ration card", "Aadhaar (for online applications)"],
        "apply": "Ask at a government hospital or Regional Cancer Centre that treats cancer.",
        "source": "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2154159&reg=3&lang=2",
    },
    "pmnrf": {
        "name": "Prime Minister's National Relief Fund",
        "benefit": "Part of the cost of treating major diseases. Not guaranteed, as funds are limited.",
        "documents": ["2 passport photos", "Residence proof", "Medical certificate with estimated cost", "Income certificate"],
        "apply": "Send the form from the PMNRF website. Treatment must be at a government or PMNRF-listed hospital.",
        "source": "https://pmnrf.gov.in/en/faqs/pmnrf",
    },
}


def match(age, state, card):
    """Return (scheme key, status, reason) for schemes worth looking at."""
    results = []
    if age >= 70:
        results.append(("vay_vandana", LIKELY, "Everyone aged 70 or above can enrol, whatever their income."))
    if state == "karnataka":
        results.append(("ab_ark", CHECK, "You live in Karnataka."))
    else:
        results.append(("pmjay", CHECK, "Eligibility depends on whether your family is on the beneficiary list."))
    if card in ("antyodaya", "bpl"):
        results.append(("hmcpf", CHECK, "This fund is for poor cancer patients below the state's poverty line."))
        results.append(("pmnrf", CHECK, "This fund helps patients who cannot afford treatment."))
    return results


class AnswerSerializer(serializers.Serializer):
    age = serializers.IntegerField(min_value=0, max_value=120)
    state = serializers.ChoiceField(choices=["karnataka", "other"])
    card = serializers.ChoiceField(choices=["antyodaya", "bpl", "apl", "none"])


@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def check_schemes(request):
    answers = AnswerSerializer(data=request.data)
    answers.is_valid(raise_exception=True)
    found = [
        {**SCHEMES[key], "id": key, "status": status, "reason": reason}
        for key, status, reason in match(**answers.validated_data)
    ]
    return Response({"checked_on": CHECKED_ON, "schemes": found})