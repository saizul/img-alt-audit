import pytest

from img_alt_audit import audit_html


def codes(html, **kw):
    return [f.code for f in audit_html(html, **kw).findings]


def test_good_alt():
    r = audit_html('<img src="team.jpg" alt="Three developers reviewing a dashboard">')
    assert r.images == 1 and r.findings == []


def test_missing_alt():
    assert codes('<img src="a.jpg">') == ["missing-alt"]


def test_self_closing():
    assert codes('<img src="a.jpg"/>') == ["missing-alt"]


def test_empty_alt_is_decorative_ok():
    assert codes('<img src="divider.svg" alt="">') == []


def test_decorative_role_without_alt_ok():
    assert codes('<img src="x.png" role="presentation">') == []
    assert codes('<img src="x.png" aria-hidden="true">') == []


def test_decorative_with_alt_warns():
    assert codes('<img src="x.png" role="none" alt="Company logo in blue">') == [
        "decorative-with-alt"
    ]


def test_aria_label_counts():
    assert codes('<img src="x.png" aria-label="Map of Dhaka offices">') == []


@pytest.mark.parametrize("alt", ["IMG_2041.jpg", "DSC_0012", "hero-banner.webp", "PXL_20260101"])
def test_filename_alt(alt):
    assert codes(f'<img src="x/y.png" alt="{alt}">') == ["filename-alt"]


def test_alt_equals_src_stem():
    assert codes('<img src="/uploads/office-front.jpg" alt="office-front">') == ["filename-alt"]


@pytest.mark.parametrize("alt", ["image", "Logo", "photo.", "icon"])
def test_generic(alt):
    assert codes(f'<img src="x.png" alt="{alt}">') == ["generic-alt"]


@pytest.mark.parametrize(
    "alt", ["Image of a red car", "Picture of the team", "a photo of rice fields"]
)
def test_redundant_prefix(alt):
    assert codes(f'<img src="x.png" alt="{alt}">') == ["redundant-prefix"]


def test_too_long():
    long = "word " * 40
    assert codes(f'<img src="x.png" alt="{long}">') == ["too-long"]
    assert codes(f'<img src="x.png" alt="{long}">', max_len=500) == []


def test_link_with_only_empty_alt_image():
    assert codes('<a href="/"><img src="logo.svg" alt=""></a>') == ["empty-link-alt"]


def test_link_with_text_and_empty_alt_ok():
    assert codes('<a href="/"><img src="logo.svg" alt=""> Home</a>') == []


def test_duplicate_alt_different_images():
    html = '<img src="a.jpg" alt="Our office"><img src="b.jpg" alt="our office">'
    assert codes(html) == ["duplicate-alt"]


def test_same_image_same_alt_not_duplicate():
    html = '<img src="a.jpg" alt="Our office"><img src="a.jpg" alt="Our office">'
    assert codes(html) == []


def test_lazy_data_src_and_line_numbers():
    r = audit_html('<p>x</p>\n\n<img data-src="lazy.jpg">')
    assert r.findings[0].src == "lazy.jpg" and r.findings[0].line == 3


def test_counts_and_dict():
    r = audit_html('<img src="a.jpg"><img src="b.jpg" alt="image">')
    assert (r.errors, r.warnings) == (1, 1)
    d = r.as_dict()
    assert d["images"] == 2 and len(d["findings"]) == 2


def test_str_finding():
    f = audit_html('<img src="a.jpg">').findings[0]
    assert "(none)" in str(f) and "missing-alt" in str(f)


def test_area_and_image_input():
    html = '<map><area href="/a" shape="rect"></map><input type="image" src="go.png">'
    assert codes(html) == ["missing-alt", "missing-alt"]
    ok = '<map><area href="/a" alt="Office"></map><input type="image" src="g.png" alt="Go">'
    assert codes(ok) == []


def test_area_empty_alt_is_error():
    assert codes('<map><area href="/a" alt=""></map>') == ["empty-link-alt"]


@pytest.mark.parametrize("alt", ["ছবি", "লোগো", "ব্যানার"])
def test_bangla_generic(alt):
    assert codes(f'<img src="x.png" alt="{alt}">') == ["generic-alt"]


def test_bangla_descriptive_ok():
    assert codes('<img src="x.png" alt="ঢাকার অফিসে আমাদের টিম">') == []
