"""
Simple Template Engine.
Supports: {% include "file" %}, {{ var }}, {% if %}{% else %}{% endif %}, {% for %}{% endfor %}
"""

import os
import re
import html

VIEWS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'views')


def render_template(template_name, context=None):
    """Load a template file and render it with the given context."""
    if context is None:
        context = {}

    path = os.path.join(VIEWS_DIR, template_name)
    with open(path, 'r', encoding='utf-8') as f:
        template = f.read()

    return _render(template, context)


def _render(template, context):
    """Process all template tags in order: includes, for, if, variables."""
    template = _process_includes(template)
    template = _process_for(template, context)
    template = _process_if(template, context)
    template = _process_vars(template, context)
    return template


def _process_includes(template):
    """Replace {% include "filename" %} with file contents."""
    def replace(match):
        filepath = os.path.join(VIEWS_DIR, match.group(1))
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                return _process_includes(f.read())
        return ''

    return re.sub(r'\{%\s*include\s+"([^"]+)"\s*%\}', replace, template)


def _process_for(template, context):
    """Replace {% for item in list %}...{% endfor %} by repeating the body."""
    def replace(match):
        var_name, list_name, body = match.group(1), match.group(2), match.group(3)
        items = context.get(list_name, [])
        result = ''
        for item in items:
            loop_ctx = dict(context)
            loop_ctx[var_name] = item
            result += _render(body, loop_ctx)
        return result

    return re.sub(
        r'\{%\s*for\s+(\w+)\s+in\s+(\w+)\s*%\}(.*?)\{%\s*endfor\s*%\}',
        replace, template, flags=re.DOTALL
    )


def _process_if(template, context):
    """Replace {% if %}...{% else %}...{% endif %}, handling nesting."""
    # Match only innermost if blocks (those with no nested {% if %} inside)
    pattern = re.compile(
        r'\{%\s*if\s+([^}]+?)\s*%\}'
        r'((?:(?!\{%\s*if\b).)*?)'
        r'(?:\{%\s*else\s*%\}((?:(?!\{%\s*if\b).)*?))?'
        r'\{%\s*endif\s*%\}',
        re.DOTALL
    )

    # Keep processing innermost blocks until none remain
    while pattern.search(template):
        def replace(match):
            condition, true_block = match.group(1).strip(), match.group(2)
            false_block = match.group(3) or ''

            eq = re.match(r'(\S+)\s*==\s*["\']?(.+?)["\']?\s*$', condition)
            if eq:
                result = str(_get_value(eq.group(1), context)) == eq.group(2)
            else:
                result = bool(_get_value(condition, context))

            return true_block if result else false_block

        template = pattern.sub(replace, template)

    return template


def _process_vars(template, context):
    """Replace {{ variable }} with HTML-escaped values."""
    def replace(match):
        value = _get_value(match.group(1).strip(), context)
        return html.escape(str(value)) if value is not None else ''

    return re.sub(r'\{\{\s*(.+?)\s*\}\}', replace, template)


def _get_value(key, context):
    """Resolve a dotted key like 'client.name' from context."""
    value = context
    for part in key.split('.'):
        if isinstance(value, dict):
            value = value.get(part)
        else:
            value = getattr(value, part, None)
        if value is None:
            return None
    return value
