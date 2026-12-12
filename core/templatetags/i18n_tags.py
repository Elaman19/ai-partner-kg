from django import template

from core.i18n import pick, ui

register = template.Library()


@register.simple_tag
def t(key):
    """{% t "nav.services" %} — строка интерфейса на текущем языке."""
    return ui(key)


@register.filter
def tr(value):
    """{{ service.title|tr }} — двуязычное поле контента на текущем языке."""
    return pick(value)
