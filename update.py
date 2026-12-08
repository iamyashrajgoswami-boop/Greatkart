from pathlib import Path
import shutil

BASE_DIR = Path(__file__).resolve().parent

MARKER_START = "<!-- GK_UNIFIED_STYLE_START -->"
MARKER_END = "<!-- GK_UNIFIED_STYLE_END -->"

SCRIPT_START = "<!-- GK_UNIFIED_SCRIPT_START -->"
SCRIPT_END = "<!-- GK_UNIFIED_SCRIPT_END -->"

UNIFIED_CSS = f"""{MARKER_START}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">

<style>
  :root {{
    --gk-bg: #f4f6fb;
    --gk-surface: #ffffff;
    --gk-border: #e2e8f0;
    --gk-text: #0f172a;
    --gk-muted: #64748b;
    --gk-primary: #2563eb;
    --gk-primary-dark: #1d4ed8;
  }}

  html, body {{
    max-width: 100%;
    overflow-x: hidden;
    background-color: var(--gk-bg) !important;
    color: var(--gk-text);
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
  }}

  img, video, iframe {{
    max-width: 100%;
  }}

  .container, .container-fluid {{
    max-width: 100%;
  }}

  /* Header & Visible Right-Aligned Cart */
  .section-header,
  header {{
    background: #ffffff !important;
    border-bottom: 1px solid var(--gk-border) !important;
    box-shadow: 0 3px 12px rgba(15, 23, 42, 0.04);
  }}

  .gk-header-row {{
    display: flex !important;
    align-items: center !important;
    flex-wrap: wrap !important;
    gap: 10px !important;
  }}

  .gk-cart-right {{
    order: 99 !important;
    margin-left: auto !important;
    margin-right: 6px !important;
    flex-shrink: 0 !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    padding: 6px 12px !important;
    border-radius: 10px !important;
    background: #eff6ff !important;
    border: 1px solid #bfdbfe !important;
    color: #1d4ed8 !important;
    text-decoration: none !important;
  }}

  /* Store Compact Modern Header Bar */
  .gk-store-bar {{
    background: linear-gradient(125deg, #0f172a 0%, #1e3a8a 65%, #2563eb 100%);
    color: #ffffff;
    border-radius: 16px;
    padding: 18px 22px;
    margin: 16px 0 20px 0;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    box-shadow: 0 12px 26px rgba(15, 23, 42, 0.14);
  }}

  .gk-store-bar h2 {{
    color: #ffffff !important;
    font-weight: 800 !important;
    font-size: 1.45rem !important;
    margin: 0 0 3px 0 !important;
    letter-spacing: -0.02em;
  }}

  .gk-store-bar p {{
    color: #cbd5e1 !important;
    font-size: 0.86rem;
    margin: 0 !important;
  }}

  .gk-count-badge {{
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.25);
    color: #ffffff;
    font-weight: 700;
    font-size: 0.82rem;
    padding: 6px 14px;
    border-radius: 999px;
    white-space: nowrap;
  }}

  /* Modern E-Commerce Product Cards */
  .card,
  .card-product-grid,
  .product-card {{
    background: var(--gk-surface) !important;
    border: 1px solid var(--gk-border) !important;
    border-radius: 16px !important;
    box-shadow: 0 6px 20px rgba(15, 23, 42, 0.05) !important;
    overflow: hidden !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
  }}

  .card-product-grid:hover,
  .product-card:hover {{
    transform: translateY(-4px);
    box-shadow: 0 14px 28px rgba(15, 23, 42, 0.1) !important;
    border-color: #93c5fd !important;
  }}

  .card .img-wrap,
  .card-product-grid .img-wrap,
  .product-card .img-wrap,
  .card img.card-img-top {{
    width: 100% !important;
    height: 220px !important;
    padding: 16px !important;
    background: linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%) !important;
    border-bottom: 1px solid #e2e8f0;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    overflow: hidden !important;
  }}

  .card .img-wrap img,
  .card-product-grid .img-wrap img,
  .product-card .img-wrap img,
  .card img.card-img-top {{
    width: auto !important;
    height: auto !important;
    max-width: 100% !important;
    max-height: 100% !important;
    object-fit: contain !important;
    display: block !important;
    margin: 0 auto !important;
    transition: transform 0.25s ease;
  }}

  .card-product-grid:hover .img-wrap img {{
    transform: scale(1.04);
  }}

  /* Sidebar Category & Filter Polish */
  .filter-group .card-header {{
    background: #ffffff !important;
    border-bottom: 1px solid #e2e8f0 !important;
    padding: 12px 16px !important;
  }}

  .filter-group .card-header .title {{
    font-weight: 800 !important;
    font-size: 0.86rem !important;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #0f172a !important;
  }}

  aside .list-group-item,
  aside .card-body a,
  .filter-group a {{
    border-radius: 9px !important;
    padding: 7px 12px !important;
    margin-bottom: 3px;
    color: #334155 !important;
    font-weight: 600;
    font-size: 0.9rem;
    text-decoration: none !important;
    display: block;
    transition: all 0.15s ease;
  }}

  aside .list-group-item:hover,
  aside .card-body a:hover,
  .filter-group a:hover {{
    background: #eff6ff !important;
    color: var(--gk-primary) !important;
  }}

  /* Buttons Polish */
  .btn {{
    border-radius: 10px !important;
    font-weight: 700 !important;
  }}

  .btn-primary {{
    background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
    border-color: #1d4ed8 !important;
    box-shadow: 0 5px 14px rgba(37, 99, 235, 0.22);
  }}

  /* Hide old plain footer once upgraded footer mounts */
  .gk-upgraded-active footer > *:not(.gk-pro-footer),
  .gk-upgraded-active .section-footer > *:not(.gk-pro-footer) {{
    display: none !important;
  }}

  /* Modern Professional Footer */
  .gk-pro-footer {{
    background: #0f172a;
    color: #cbd5e1;
    border-top: 3px solid #2563eb;
    padding: 36px 20px 20px 20px;
    margin-top: 36px;
  }}

  .gk-footer-inner {{
    max-width: 1200px;
    margin: 0 auto;
  }}

  .gk-footer-grid {{
    display: grid;
    grid-template-columns: 1.5fr 1fr 1fr 1.2fr;
    gap: 24px;
    padding-bottom: 24px;
    border-bottom: 1px solid rgba(148, 163, 184, 0.18);
  }}

  .gk-footer-brand {{
    font-size: 1.25rem;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 8px;
  }}

  .gk-footer-desc {{
    font-size: 0.88rem;
    color: #94a3b8;
    line-height: 1.6;
  }}

  .gk-footer-heading {{
    font-size: 0.9rem;
    font-weight: 700;
    color: #ffffff;
    margin-bottom: 10px;
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }}

  .gk-footer-links {{
    list-style: none;
    padding: 0;
    margin: 0;
  }}

  .gk-footer-links li {{
    margin-bottom: 7px;
  }}

  .gk-footer-links a {{
    color: #cbd5e1;
    text-decoration: none;
    font-size: 0.88rem;
  }}

  .gk-footer-links a:hover {{
    color: #60a5fa;
  }}

  .gk-footer-contact-item {{
    font-size: 0.86rem;
    color: #cbd5e1;
    margin-bottom: 8px;
    line-height: 1.5;
    word-break: break-word;
  }}

  .gk-footer-contact-item i {{
    color: #60a5fa;
    width: 18px;
    margin-right: 6px;
  }}

  .gk-footer-bottom {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding-top: 16px;
    font-size: 0.84rem;
    color: #94a3b8;
  }}

  .gk-payment-pills {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }}

  .gk-pay-pill {{
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.14);
    color: #f8fafc;
    font-size: 0.76rem;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 6px;
  }}

  @media (max-width: 991.98px) {{
    .gk-footer-grid {{
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }}
  }}

  @media (max-width: 767.98px) {{
    .gk-store-bar {{
      padding: 16px;
      border-radius: 14px;
    }}

    .card .img-wrap,
    .card-product-grid .img-wrap,
    .product-card .img-wrap,
    .card img.card-img-top {{
      height: 195px !important;
      padding: 10px !important;
    }}

    .gk-pro-footer {{
      padding: 28px 16px 18px 16px;
    }}

    .gk-footer-grid {{
      grid-template-columns: 1fr;
      gap: 18px;
    }}

    .gk-footer-bottom {{
      flex-direction: column;
      align-items: flex-start;
    }}

    .table-responsive {{
      display: block;
      width: 100%;
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
    }}
  }}
</style>
{MARKER_END}"""

UNIFIED_SCRIPT = f"""{SCRIPT_START}
<script>
  document.addEventListener("DOMContentLoaded", function () {{
    /* Keep cart clearly visible on the right side without edge clipping */
    document.querySelectorAll('a[href*="/cart"], a[href*="cart"]').forEach(function (el) {{
      if (el.closest("header, nav, .section-header")) {{
        el.classList.add("gk-cart-right");
        if (el.parentElement) {{
          el.parentElement.classList.add("gk-header-row");
        }}
      }}
    }});

    /* Clean modern header strip on /store/ */
    if (window.location.pathname.indexOf("/store") !== -1 && !document.querySelector(".gk-store-bar")) {{
      var headings = Array.from(document.querySelectorAll("h1, h2, h3, h4"));
      var storeHeading = headings.find(function (h) {{
        return h.textContent && h.textContent.trim().toLowerCase() === "our store";
      }});
      if (storeHeading && storeHeading.parentElement) {{
        var countText = "";
        var siblingText = storeHeading.parentElement.textContent || "";
        var match = siblingText.match(/\\d+\\s+Items?\\s+found/i);
        if (match) {{
          countText = match[0];
        }}

        var bar = document.createElement("div");
        bar.className = "gk-store-bar";
        bar.innerHTML =
          '<div>' +
            '<h2>Our Store</h2>' +
            '<p>Curated apparel, footwear &amp; daily essentials with instant cart &amp; Razorpay checkout.</p>' +
          '</div>' +
          (countText ? '<span class="gk-count-badge">' + countText + '</span>' : '');

        storeHeading.parentElement.insertBefore(bar, storeHeading);
        storeHeading.style.display = "none";
      }}
    }}

    /* Mount Clean Professional Footer */
    var footerHost = document.querySelector("footer, .section-footer");
    if (footerHost && !footerHost.querySelector(".gk-pro-footer")) {{
      var proFooter = document.createElement("div");
      proFooter.className = "gk-pro-footer";
      proFooter.innerHTML =
        '<div class="gk-footer-inner">' +
          '<div class="gk-footer-grid">' +
            '<div>' +
              '<div class="gk-footer-brand">GreatKart</div>' +
              '<div class="gk-footer-desc">Curated everyday apparel, footwear, and lifestyle essentials built for clean shopping, fast cart updates, and reliable order flow.</div>' +
            '</div>' +
            '<div>' +
              '<div class="gk-footer-heading">Quick Links</div>' +
              '<ul class="gk-footer-links">' +
                '<li><a href="/">Home</a></li>' +
                '<li><a href="/store/">Store</a></li>' +
                '<li><a href="/cart/">Shopping Cart</a></li>' +
              '</ul>' +
            '</div>' +
            '<div>' +
              '<div class="gk-footer-heading">Customer Care</div>' +
              '<ul class="gk-footer-links">' +
                '<li><a href="/store/">Browse Catalog</a></li>' +
                '<li><a href="/cart/">Order Summary</a></li>' +
                '<li><a href="/store/help-support/">Help &amp; Support</a></li>' +
              '</ul>' +
            '</div>' +
            '<div>' +
              '<div class="gk-footer-heading">Contact &amp; Studio</div>' +
              '<div class="gk-footer-contact-item"><i class="fas fa-envelope"></i> support@greatkart.in</div>' +
              '<div class="gk-footer-contact-item"><i class="fas fa-map-marker-alt"></i> Kanpur, Uttar Pradesh</div>' +
            '</div>' +
          '</div>' +
          '<div class="gk-footer-bottom">' +
            '<div>&copy; 2026 GreatKart. All rights reserved.</div>' +
            '<div class="gk-payment-pills">' +
              '<span class="gk-pay-pill">Razorpay</span>' +
              '<span class="gk-pay-pill">UPI</span>' +
              '<span class="gk-pay-pill">Cards</span>' +
            '</div>' +
          '</div>' +
        '</div>';

      footerHost.appendChild(proFooter);
      document.body.classList.add("gk-upgraded-active");
    }}
  }});
</script>
{SCRIPT_END}"""


def backup_file(path: Path) -> None:
    if path.exists():
        shutil.copy2(path, path.with_suffix(path.suffix + ".bak"))


def replace_or_insert(content: str, start_tag: str, end_tag: str, new_block: str, anchor: str, before: bool = True) -> str:
    if start_tag in content and end_tag in content:
        s = content.index(start_tag)
        e = content.index(end_tag) + len(end_tag)
        return content[:s] + new_block + content[e:]
    if anchor in content:
        if before:
            return content.replace(anchor, new_block + "\n" + anchor, 1)
        return content.replace(anchor, anchor + "\n" + new_block, 1)
    return content + "\n" + new_block


def update_base_html() -> None:
    base_path = BASE_DIR / "templates" / "base.html"
    if not base_path.exists():
        print("[SKIP] templates/base.html not found")
        return

    backup_file(base_path)
    content = base_path.read_text(encoding="utf-8")
    content = replace_or_insert(content, MARKER_START, MARKER_END, UNIFIED_CSS, "</head>", before=True)
    content = replace_or_insert(content, SCRIPT_START, SCRIPT_END, UNIFIED_SCRIPT, "</body>", before=True)
    base_path.write_text(content, encoding="utf-8")
    print("[OK] Updated templates/base.html")


def update_help_support_html() -> None:
    support_path = BASE_DIR / "templates" / "help_support.html"
    backup_file(support_path)
    html = """{% extends 'base.html' %}
{% load static %}

{% block title %}Help & Support | GreatKart{% endblock %}

{% block content %}
<div class="container py-4">
  <div class="p-4 p-md-5 mb-4 text-white" style="background: linear-gradient(125deg, #0f172a 0%, #1e3a8a 60%, #2563eb 100%); border-radius: 18px;">
    <span class="badge badge-light mb-2 px-3 py-1" style="border-radius: 999px;">GreatKart Customer Care</span>
    <h1 class="font-weight-bold mb-2" style="font-size: 1.85rem;">How Can We Help You Today?</h1>
    <p class="mb-0" style="color: #cbd5e1; max-width: 680px;">
      Find clear answers about orders, shopping cart updates, shipping timelines, returns &amp; exchanges, and Razorpay checkout.
    </p>
  </div>

  <div class="row mb-3">
    <div class="col-sm-6 col-lg-3 mb-3">
      <div class="card p-3 h-100">
        <h6 class="font-weight-bold mb-1"><i class="fas fa-shopping-bag text-primary mr-2"></i>Orders &amp; Cart</h6>
        <p class="text-muted small mb-0">Adjust item quantities, review prices, and check order totals before payment.</p>
      </div>
    </div>
    <div class="col-sm-6 col-lg-3 mb-3">
      <div class="card p-3 h-100">
        <h6 class="font-weight-bold mb-1"><i class="fas fa-shipping-fast text-primary mr-2"></i>Shipping &amp; Delivery</h6>
        <p class="text-muted small mb-0">Order dispatch within 1–2 business days and standard delivery in 3–7 business days.</p>
      </div>
    </div>
    <div class="col-sm-6 col-lg-3 mb-3">
      <div class="card p-3 h-100">
        <h6 class="font-weight-bold mb-1"><i class="fas fa-undo-alt text-primary mr-2"></i>Returns &amp; Refunds</h6>
        <p class="text-muted small mb-0">Unused items with original tags are eligible for return/refund review.</p>
      </div>
    </div>
    <div class="col-sm-6 col-lg-3 mb-3">
      <div class="card p-3 h-100">
        <h6 class="font-weight-bold mb-1"><i class="fas fa-shield-alt text-primary mr-2"></i>Payments &amp; Billing</h6>
        <p class="text-muted small mb-0">Secure online checkout via Razorpay (UPI, cards, and supported methods).</p>
      </div>
    </div>
  </div>

  <div class="row">
    <div class="col-lg-8 mb-4">
      <div class="card p-4">
        <h4 class="font-weight-bold mb-3">Frequently Asked Questions</h4>

        <div id="gkFaqAccordion">
          <div class="border rounded mb-2 overflow-hidden">
            <button class="btn btn-light btn-block text-left font-weight-bold py-3 px-3" type="button" data-toggle="collapse" data-target="#faq1">
              1. How do I update item quantities in my shopping cart?
            </button>
            <div id="faq1" class="collapse show px-3 py-2 bg-light text-muted small" data-parent="#gkFaqAccordion">
              Open Shopping Cart and use the quantity controls to update counts or remove items before moving to checkout.
            </div>
          </div>

          <div class="border rounded mb-2 overflow-hidden">
            <button class="btn btn-light btn-block text-left font-weight-bold py-3 px-3 collapsed" type="button" data-toggle="collapse" data-target="#faq2">
              2. How are tax and final order totals calculated?
            </button>
            <div id="faq2" class="collapse px-3 py-2 bg-light text-muted small" data-parent="#gkFaqAccordion">
              Item prices are combined with applicable tax on cart/checkout summary so you can review the full payable total clearly.
            </div>
          </div>

          <div class="border rounded mb-2 overflow-hidden">
            <button class="btn btn-light btn-block text-left font-weight-bold py-3 px-3 collapsed" type="button" data-toggle="collapse" data-target="#faq3">
              3. Which payment options are supported at checkout?
            </button>
            <div id="faq3" class="collapse px-3 py-2 bg-light text-muted small" data-parent="#gkFaqAccordion">
              GreatKart uses Razorpay checkout supporting UPI, cards, and online payment options.
            </div>
          </div>

          <div class="border rounded overflow-hidden">
            <button class="btn btn-light btn-block text-left font-weight-bold py-3 px-3 collapsed" type="button" data-toggle="collapse" data-target="#faq4">
              4. What if I receive a damaged or incorrect item?
            </button>
            <div id="faq4" class="collapse px-3 py-2 bg-light text-muted small" data-parent="#gkFaqAccordion">
              Keep the product unused in original packaging with tags and contact support@greatkart.in with your order details.
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="col-lg-4 mb-4">
      <div class="card p-4">
        <h5 class="font-weight-bold mb-3">Direct Support</h5>
        <p class="small mb-2"><strong>Email:</strong> support@greatkart.in</p>
        <p class="small mb-2"><strong>Location:</strong> Kanpur, Uttar Pradesh</p>
        <p class="small text-muted mb-3"><strong>Hours:</strong> Mon – Sat, 10:00 AM – 7:00 PM IST</p>
        <div class="d-flex flex-wrap" style="gap: 8px;">
          <a href="/store/" class="btn btn-primary btn-sm">Back to Store</a>
          <a href="/cart/" class="btn btn-outline-primary btn-sm">Open Cart</a>
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
"""
    support_path.write_text(html, encoding="utf-8")
    print("[OK] Updated templates/help_support.html")


def update_store_urls_and_views() -> None:
    urls_path = BASE_DIR / "store" / "urls.py"
    if urls_path.exists():
        backup_file(urls_path)
        u_content = urls_path.read_text(encoding="utf-8")
        route_line = "    path('help-support/', views.help_support, name='help_support'),\n"
        if "help-support/" not in u_content:
            target = "    path('<slug:category_slug>/', views.store, name='products_by_category'),"
            if target in u_content:
                u_content = u_content.replace(target, route_line + target, 1)
            else:
                u_content += "\n" + route_line
            urls_path.write_text(u_content, encoding="utf-8")
            print("[OK] Added help-support route to store/urls.py")

    views_path = BASE_DIR / "store" / "views.py"
    if views_path.exists():
        backup_file(views_path)
        v_content = views_path.read_text(encoding="utf-8")
        if "def help_support(" not in v_content:
            v_content += "\n\ndef help_support(request):\n    return render(request, 'help_support.html')\n"
            views_path.write_text(v_content, encoding="utf-8")
            print("[OK] Added help_support view to store/views.py")


if __name__ == "__main__":
    update_base_html()
    update_help_support_html()
    update_store_urls_and_views()
    print("\nAll updates completed! Refresh browser now.")