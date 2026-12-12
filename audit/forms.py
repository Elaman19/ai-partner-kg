from django import forms

from core.i18n import pick

from .questions import QUESTIONS


class AuditForm(forms.Form):
    """Форма строится из QUESTIONS. Обязательны все вопросы, кроме pains."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for q in QUESTIONS:
            choices = [(value, pick(label)) for value, label in q["options"]]
            if q["multi"]:
                field = forms.MultipleChoiceField(choices=choices, required=q["key"] != "pains")
            else:
                field = forms.ChoiceField(choices=choices)
            field.label = pick(q["label"])
            self.fields[q["key"]] = field
