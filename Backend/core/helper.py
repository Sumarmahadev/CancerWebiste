"""Help assistant. It only returns checked answers written below; it never invents one.

No outside AI service is called and questions are not saved.
Have the Kannada and Hindi text reviewed by a fluent reader before real use.
"""
import re

from rest_framework import serializers
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

WHO_CANCER = "https://www.who.int/news-room/fact-sheets/detail/cancer"
WHO_BREAST = "https://www.who.int/news-room/fact-sheets/detail/breast-cancer"
WHO_CERVICAL = "https://www.who.int/news-room/fact-sheets/detail/cervical-cancer"
CDC_FEVER = "https://www.cdc.gov/cancer-preventing-infections/patients/fever.html"

# Order matters: urgent topics first, then specific ones before general ones.
TOPICS = [
    {
        "id": "crisis",
        "urgent": True,
        "keywords": ["suicide", "kill myself", "want to die", "end my life", "self harm", "hurt myself",
                     "ಆತ್ಮಹತ್ಯೆ", "ಸಾಯಬೇಕು", "आत्महत्या", "मरना चाहता", "मरना चाहती"],
        "en": "I am really sorry you are going through this. You deserve help right now. Call Tele-MANAS on 14416 (free, 24 hours). If you are in immediate danger, call 112. Please also ask someone you trust to stay with you.",
        "kn": "ನೀವು ಇದನ್ನು ಅನುಭವಿಸುತ್ತಿರುವುದಕ್ಕೆ ನನಗೆ ತುಂಬಾ ಬೇಸರವಾಗಿದೆ. ನಿಮಗೆ ಈಗಲೇ ಸಹಾಯ ಸಿಗಬೇಕು. ಟೆಲಿ-ಮನಸ್ 14416 ಗೆ ಕರೆ ಮಾಡಿ (ಉಚಿತ, 24 ಗಂಟೆ). ತಕ್ಷಣದ ಅಪಾಯವಿದ್ದರೆ 112 ಗೆ ಕರೆ ಮಾಡಿ. ನೀವು ನಂಬುವ ಒಬ್ಬರನ್ನು ನಿಮ್ಮ ಜೊತೆ ಇರಲು ಕೇಳಿ.",
        "hi": "आप जिस दौर से गुज़र रहे हैं, उसके लिए मुझे बहुत दुख है। आपको अभी मदद मिलनी चाहिए। टेली-मानस 14416 पर फ़ोन करें (मुफ़्त, 24 घंटे)। तुरंत ख़तरा हो तो 112 पर फ़ोन करें। किसी भरोसेमंद व्यक्ति से अपने साथ रहने को कहें।",
    },
    {
        "id": "emergency",
        "urgent": True,
        "keywords": ["can't breathe", "cannot breathe", "breathing problem", "unconscious", "heavy bleeding", "chest pain",
                     "ಉಸಿರಾಟ", "ಪ್ರಜ್ಞೆ", "ತೀವ್ರ ರಕ್ತಸ್ರಾವ", "सांस", "बेहोश", "बहुत खून"],
        "en": "This may be an emergency. Call 112 or go to the nearest hospital now. Do not wait for an online answer.",
        "kn": "ಇದು ತುರ್ತು ಪರಿಸ್ಥಿತಿ ಇರಬಹುದು. ಈಗಲೇ 112 ಗೆ ಕರೆ ಮಾಡಿ ಅಥವಾ ಹತ್ತಿರದ ಆಸ್ಪತ್ರೆಗೆ ಹೋಗಿ.",
        "hi": "यह आपात स्थिति हो सकती है। अभी 112 पर फ़ोन करें या नज़दीकी अस्पताल जाएँ।",
    },
    {
        "id": "fever",
        "urgent": True,
        "source": CDC_FEVER,
        "keywords": ["fever", "temperature", "ಜ್ವರ", "बुखार"],
        "en": "During chemotherapy, a temperature of 38°C (100.4°F) or higher is a medical emergency. Call your cancer doctor immediately or go to hospital, and tell them you are on chemotherapy.",
        "kn": "ಕೀಮೋಥೆರಪಿ ಸಮಯದಲ್ಲಿ 38°C (100.4°F) ಅಥವಾ ಹೆಚ್ಚು ಜ್ವರ ತುರ್ತು ಪರಿಸ್ಥಿತಿ. ತಕ್ಷಣ ನಿಮ್ಮ ಕ್ಯಾನ್ಸರ್ ವೈದ್ಯರಿಗೆ ಕರೆ ಮಾಡಿ ಅಥವಾ ಆಸ್ಪತ್ರೆಗೆ ಹೋಗಿ. ನೀವು ಕೀಮೋ ಪಡೆಯುತ್ತಿದ್ದೀರಿ ಎಂದು ತಿಳಿಸಿ.",
        "hi": "कीमोथेरेपी के दौरान 38°C (100.4°F) या उससे ज़्यादा बुखार आपात स्थिति है। तुरंत अपने कैंसर डॉक्टर को फ़ोन करें या अस्पताल जाएँ, और बताएँ कि आपकी कीमो चल रही है।",
    },
    {
        "id": "hpv",
        "source": WHO_CERVICAL,
        "keywords": ["hpv", "vaccine", "vaccination", "ಲಸಿಕೆ", "टीका", "वैक्सीन"],
        "en": "The HPV vaccine helps prevent cervical cancer. WHO advises it for girls aged 9 to 14. Ask a doctor about the dose and about other age groups.",
        "kn": "HPV ಲಸಿಕೆ ಗರ್ಭಕಂಠದ ಕ್ಯಾನ್ಸರ್ ತಡೆಯಲು ಸಹಾಯ ಮಾಡುತ್ತದೆ. 9 ರಿಂದ 14 ವರ್ಷದ ಹೆಣ್ಣುಮಕ್ಕಳಿಗೆ WHO ಇದನ್ನು ಸಲಹೆ ಮಾಡುತ್ತದೆ. ಡೋಸ್ ಬಗ್ಗೆ ವೈದ್ಯರನ್ನು ಕೇಳಿ.",
        "hi": "HPV टीका गर्भाशय-ग्रीवा (सर्वाइकल) कैंसर से बचाव में मदद करता है। WHO इसे 9 से 14 साल की लड़कियों के लिए सुझाता है। खुराक के बारे में डॉक्टर से पूछें।",
    },
    {
        "id": "cervical",
        "source": WHO_CERVICAL,
        "keywords": ["cervical", "cervix", "ಗರ್ಭಕಂಠ", "सर्वाइकल", "गर्भाशय"],
        "en": "See a doctor for unusual bleeding (between periods, after sex or after menopause), foul-smelling discharge, or persistent pelvic or back pain. WHO advises HPV testing every 5 to 10 years from age 30, and earlier and more often for women with HIV.",
        "kn": "ಅಸಹಜ ರಕ್ತಸ್ರಾವ (ಮುಟ್ಟಿನ ನಡುವೆ, ಲೈಂಗಿಕ ಸಂಪರ್ಕದ ನಂತರ ಅಥವಾ ಮುಟ್ಟು ನಿಂತ ನಂತರ), ದುರ್ವಾಸನೆಯ ಸ್ರಾವ ಅಥವಾ ನಿರಂತರ ಸೊಂಟ/ಬೆನ್ನು ನೋವು ಇದ್ದರೆ ವೈದ್ಯರನ್ನು ಕಾಣಿ. 30 ವರ್ಷದಿಂದ ಪ್ರತಿ 5 ರಿಂದ 10 ವರ್ಷಕ್ಕೊಮ್ಮೆ HPV ಪರೀಕ್ಷೆಯನ್ನು WHO ಸಲಹೆ ಮಾಡುತ್ತದೆ.",
        "hi": "असामान्य रक्तस्राव (माहवारी के बीच, यौन संबंध के बाद या रजोनिवृत्ति के बाद), बदबूदार स्राव या लगातार पेड़ू/कमर दर्द हो तो डॉक्टर को दिखाएँ। WHO 30 साल की उम्र से हर 5 से 10 साल में HPV जाँच की सलाह देता है।",
    },
    {
        "id": "breast",
        "source": WHO_BREAST,
        "keywords": ["breast", "ಸ್ತನ", "स्तन", "ब्रेस्ट"],
        "en": "See a doctor for a lump or thickening (even if painless), a change in the breast's size or shape, skin dimpling or redness, or nipple changes or discharge. Most lumps are not cancer, but each one should be checked.",
        "kn": "ಗಡ್ಡೆ (ನೋವಿಲ್ಲದಿದ್ದರೂ), ಸ್ತನದ ಗಾತ್ರ ಅಥವಾ ಆಕಾರದಲ್ಲಿ ಬದಲಾವಣೆ, ಚರ್ಮದಲ್ಲಿ ಬದಲಾವಣೆ, ಅಥವಾ ತೊಟ್ಟಿನಿಂದ ಸ್ರಾವ ಇದ್ದರೆ ವೈದ್ಯರನ್ನು ಕಾಣಿ. ಹೆಚ್ಚಿನ ಗಡ್ಡೆಗಳು ಕ್ಯಾನ್ಸರ್ ಅಲ್ಲ, ಆದರೂ ಪರೀಕ್ಷಿಸಿಕೊಳ್ಳಿ.",
        "hi": "गाँठ (दर्द न हो तब भी), स्तन के आकार में बदलाव, त्वचा में बदलाव या निप्पल से रिसाव हो तो डॉक्टर को दिखाएँ। ज़्यादातर गाँठें कैंसर नहीं होतीं, फिर भी जाँच कराएँ।",
    },
    {
        "id": "money",
        "link": "/schemes",
        "keywords": ["money", "cost", "scheme", "insurance", "financial", "ayushman", "ಹಣ", "ಯೋಜನೆ", "ಖರ್ಚು", "पैसा", "पैसे", "योजना", "खर्च"],
        "en": "Government schemes may help with treatment costs. Use the Financial help page to see which ones to check.",
        "kn": "ಚಿಕಿತ್ಸೆಯ ಖರ್ಚಿಗೆ ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು ನೆರವಾಗಬಹುದು. ಯಾವುದನ್ನು ಪರಿಶೀಲಿಸಬೇಕು ಎಂದು ತಿಳಿಯಲು Financial help ಪುಟ ನೋಡಿ.",
        "hi": "इलाज के खर्च में सरकारी योजनाएँ मदद कर सकती हैं। कौन-सी योजना देखनी है, यह Financial help पेज पर देखें।",
    },
    {
        "id": "blood",
        "link": "/request-blood",
        "keywords": ["blood", "platelet", "platelets", "donor", "ರಕ್ತದಾನ", "ರಕ್ತ ಬೇಕು", "प्लेटलेट", "रक्तदान", "खून चाहिए"],
        "en": "Contact the hospital blood bank first. You can also post a request on the Request blood page.",
        "kn": "ಮೊದಲು ಆಸ್ಪತ್ರೆಯ ರಕ್ತನಿಧಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ. Request blood ಪುಟದಲ್ಲಿಯೂ ಮನವಿ ಹಾಕಬಹುದು.",
        "hi": "पहले अस्पताल के ब्लड बैंक से संपर्क करें। Request blood पेज पर भी अनुरोध डाल सकते हैं।",
    },
    {
        "id": "screening",
        "link": "/camps",
        "source": WHO_CANCER,
        "keywords": ["screening", "camp", "test", "checkup", "check-up", "ತಪಾಸಣೆ", "ಶಿಬಿರ", "जाँच", "जांच", "शिविर"],
        "en": "Screening looks for signs of cancer before symptoms appear. Which test suits you depends on your age and risk, so ask a doctor. See Find camps for camps near you.",
        "kn": "ಲಕ್ಷಣಗಳು ಕಾಣುವ ಮೊದಲೇ ಕ್ಯಾನ್ಸರ್ ಸೂಚನೆಗಳನ್ನು ತಪಾಸಣೆ ಹುಡುಕುತ್ತದೆ. ನಿಮಗೆ ಯಾವ ಪರೀಕ್ಷೆ ಸೂಕ್ತ ಎಂದು ವೈದ್ಯರನ್ನು ಕೇಳಿ. ಹತ್ತಿರದ ಶಿಬಿರಗಳಿಗೆ Find camps ನೋಡಿ.",
        "hi": "स्क्रीनिंग लक्षण दिखने से पहले कैंसर के संकेत खोजती है। आपके लिए कौन-सी जाँच सही है, डॉक्टर से पूछें। नज़दीकी शिविर Find camps पर देखें।",
    },
    {
        "id": "prevention",
        "source": WHO_CANCER,
        "keywords": ["prevent", "prevention", "avoid", "risk", "tobacco", "ತಡೆ", "ತಂಬಾಕು", "बचाव", "रोकथाम", "तंबाकू"],
        "en": "Lower your risk: avoid tobacco and alcohol, keep a healthy weight, stay active, eat fruit and vegetables, and take HPV and hepatitis B vaccines if advised.",
        "kn": "ಅಪಾಯ ಕಡಿಮೆ ಮಾಡಲು: ತಂಬಾಕು ಮತ್ತು ಮದ್ಯ ಬಿಡಿ, ಆರೋಗ್ಯಕರ ತೂಕ ಕಾಪಾಡಿ, ಚಟುವಟಿಕೆಯಿಂದಿರಿ, ಹಣ್ಣು-ತರಕಾರಿ ತಿನ್ನಿ, ವೈದ್ಯರು ಸಲಹೆ ನೀಡಿದರೆ HPV ಮತ್ತು ಹೆಪಟೈಟಿಸ್ ಬಿ ಲಸಿಕೆ ಪಡೆಯಿರಿ.",
        "hi": "जोखिम घटाएँ: तंबाकू और शराब से बचें, स्वस्थ वज़न रखें, सक्रिय रहें, फल-सब्ज़ी खाएँ, और सलाह मिलने पर HPV व हेपेटाइटिस बी के टीके लगवाएँ।",
    },
    {
        "id": "symptoms",
        "source": WHO_CANCER,
        "keywords": ["symptom", "symptoms", "signs", "lump", "ಲಕ್ಷಣ", "ಗಡ್ಡೆ", "लक्षण", "गाँठ", "गांठ"],
        "en": "Signs differ between cancers. See a doctor about any new lump, unusual bleeding or other change that does not go away. You can ask me about breast or cervical cancer.",
        "kn": "ಲಕ್ಷಣಗಳು ಕ್ಯಾನ್ಸರ್‌ನಿಂದ ಕ್ಯಾನ್ಸರ್‌ಗೆ ಬೇರೆಯಾಗಿರುತ್ತವೆ. ಹೊಸ ಗಡ್ಡೆ, ಅಸಹಜ ರಕ್ತಸ್ರಾವ ಅಥವಾ ಹೋಗದ ಬದಲಾವಣೆ ಇದ್ದರೆ ವೈದ್ಯರನ್ನು ಕಾಣಿ.",
        "hi": "लक्षण अलग-अलग कैंसर में अलग होते हैं। नई गाँठ, असामान्य रक्तस्राव या कोई बदलाव जो ठीक न हो, तो डॉक्टर को दिखाएँ।",
    },
]

FALLBACK = {
    "en": "I don't have a checked answer for that. Please ask your doctor. You can ask me about symptoms, screening, the HPV vaccine, fever during chemotherapy, costs or blood.",
    "kn": "ಇದಕ್ಕೆ ನನ್ನ ಬಳಿ ಪರಿಶೀಲಿಸಿದ ಉತ್ತರವಿಲ್ಲ. ದಯವಿಟ್ಟು ವೈದ್ಯರನ್ನು ಕೇಳಿ. ಲಕ್ಷಣಗಳು, ತಪಾಸಣೆ, HPV ಲಸಿಕೆ, ಜ್ವರ, ಖರ್ಚು ಅಥವಾ ರಕ್ತದ ಬಗ್ಗೆ ಕೇಳಬಹುದು.",
    "hi": "इसका जाँचा हुआ जवाब मेरे पास नहीं है। कृपया डॉक्टर से पूछें। आप लक्षण, जाँच, HPV टीका, बुखार, खर्च या खून के बारे में पूछ सकते हैं।",
}


def mentions(text, keyword):
    if keyword.isascii():  # whole words only, so "camp" does not match "campaign"
        return re.search(rf"\b{re.escape(keyword)}s?\b", text) is not None
    return keyword in text


def find_topic(question):
    text = question.lower().replace("’", "'")
    return next((t for t in TOPICS if any(mentions(text, k) for k in t["keywords"])), None)


class QuestionSerializer(serializers.Serializer):
    question = serializers.CharField(max_length=300)
    language = serializers.ChoiceField(choices=["en", "kn", "hi"], default="en")


@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def ask(request):
    data = QuestionSerializer(data=request.data)
    data.is_valid(raise_exception=True)
    language = data.validated_data["language"]
    topic = find_topic(data.validated_data["question"])
    if not topic:
        return Response({"answer": FALLBACK[language], "urgent": False, "source": None, "link": None})
    return Response({
        "answer": topic[language],
        "urgent": topic.get("urgent", False),
        "source": topic.get("source"),
        "link": topic.get("link"),
    })