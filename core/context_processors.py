from django.conf import settings
from django.urls import translate_url

from .content import NICHES, SERVICES
from .i18n import current_lang


def site(request):
    lang = current_lang()
    return {
        "SITE_NAME": settings.SITE_NAME,
        "CONTACT_PHONE": settings.CONTACT_PHONE,
        "CONTACT_WHATSAPP": settings.CONTACT_WHATSAPP,
        "CONTACT_TELEGRAM": settings.CONTACT_TELEGRAM,
        "LANG": lang,
        "LANG_URLS": {
            "ru": translate_url(request.path, "ru"),
            "ky": translate_url(request.path, "ky"),
        },
        "NAV_SERVICES": SERVICES,
        "NAV_NICHES": NICHES,
    }
