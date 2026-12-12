import re

from django import forms

from core.content import NICHE_CHOICES
from core.i18n import pick, ui

from .models import Lead

PHONE_RE = re.compile(r"^\+?[\d\s\-()]{7,20}$")


class LeadForm(forms.ModelForm):
    consent = forms.BooleanField(required=True)
    # Honeypot: невидимое поле, люди его не заполняют, боты — заполняют.
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))
    source = forms.ChoiceField(choices=Lead.Source.choices, required=False, widget=forms.HiddenInput)
    niche = forms.ChoiceField(required=False)

    class Meta:
        model = Lead
        fields = ["name", "phone", "business", "niche", "message", "source"]
        widgets = {
            "message": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["niche"].choices = [("", "—")] + [(k, pick(v)) for k, v in NICHE_CHOICES]
        labels = {
            "name": "form.name",
            "phone": "form.phone",
            "business": "form.business",
            "niche": "form.niche",
            "message": "form.message",
            "consent": "form.consent",
        }
        for field, key in labels.items():
            self.fields[field].label = ui(key)
        self.fields["phone"].widget.attrs.update({"inputmode": "tel", "placeholder": "+996 …"})
        self.fields["name"].widget.attrs.update({"autocomplete": "name"})

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        if not PHONE_RE.match(phone):
            raise forms.ValidationError(ui("form.errors"))
        return phone

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("spam")
        return ""

    def clean_source(self):
        return self.cleaned_data.get("source") or Lead.Source.FORM
