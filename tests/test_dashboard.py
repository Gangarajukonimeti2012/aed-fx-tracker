from src import build_dashboard


def test_render_fills_both_placeholders():
    page = build_dashboard.render({"INR": {"daily": []}}, "9.9.9", "__DATA__|__VERSION__")
    assert page == '{"INR":{"daily":[]}}|9.9.9'


def test_template_has_placeholders():
    template = build_dashboard.TEMPLATE.read_text()
    assert "__DATA__" in template
    assert "__VERSION__" in template
