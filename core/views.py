from django.http import Http404
from django.shortcuts import render

from demo.scenarios import SCENARIOS
from leads.forms import LeadForm

from .content import FAQ, NICHES, PACKAGES, SERVICES, STEPS, WHY, get_niche, get_service


def home(request):
    return render(
        request,
        "core/home.html",
        {
            "services": SERVICES,
            "niches": NICHES,
            "steps": STEPS,
            "packages": PACKAGES,
            "faq": FAQ,
            "why": WHY,
            "scenarios": SCENARIOS,
            "lead_form": LeadForm(initial={"source": "form"}),
        },
    )


def service_detail(request, slug):
    service = get_service(slug)
    if service is None:
        raise Http404
    return render(
        request,
        "core/service_detail.html",
        {
            "service": service,
            "others": [s for s in SERVICES if s["slug"] != slug],
            "lead_form": LeadForm(initial={"source": "form"}),
        },
    )


def niche_detail(request, slug):
    niche = get_niche(slug)
    if niche is None:
        raise Http404
    scenario = next((s for s in SCENARIOS if s["slug"] == niche["scenario"]), None)
    return render(
        request,
        "core/niche_detail.html",
        {
            "niche": niche,
            "scenarios": [scenario] if scenario else [],
            "lead_form": LeadForm(initial={"source": "form", "niche": _niche_choice(slug)}),
        },
    )


def privacy(request):
    return render(request, "core/privacy.html")


def _niche_choice(niche_slug):
    return {"clinics": "clinic", "education": "education", "retail": "retail"}.get(niche_slug, "")
