from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from core.i18n import current_lang

from .forms import LeadForm
from .telegram import notify_new_lead

UTM_KEYS = ("utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term")


@require_http_methods(["GET", "POST"])
def contact(request):
    if request.method == "POST":
        form = LeadForm(request.POST)
        if form.is_valid():
            lead = form.save(commit=False)
            lead.language = current_lang()
            utm = {k: request.POST.get(k) for k in UTM_KEYS if request.POST.get(k)}
            lead.utm = utm or None
            if lead.source == "audit":
                lead.audit_answers = request.session.get("audit")
            lead.save()
            notify_new_lead(lead)
            return redirect("leads:thanks")
    else:
        form = LeadForm(initial={"source": "form"})
    return render(request, "leads/contact.html", {"lead_form": form})


def thanks(request):
    return render(request, "leads/thanks.html")
