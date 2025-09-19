# chatbot/views.py
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.http import require_POST, require_GET
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_exempt
from django.shortcuts import render
from django.conf import settings

# Try to use real models if present (optional)
try:
    from catalog.models import Category, Product   # adjust if your app name differs
except Exception:
    Category = None
    Product = None

SAMPLE_CATEGORIES = [
    {"id": "c1", "name": "Mobiles"},
    {"id": "c2", "name": "Laptops"},
    {"id": "c3", "name": "Headphones"},
]

SAMPLE_PRODUCTS = {
    "c1": [
        {"id": "p1", "title": "Phone A", "price": "₹12,999"},
        {"id": "p2", "title": "Phone B", "price": "₹9,499"},
    ],
    "c2": [
        {"id": "p3", "title": "Laptop X", "price": "₹45,000"},
        {"id": "p4", "title": "Laptop Y", "price": "₹55,000"},
        {"id": "p5", "title": "Laptop Z", "price": "₹65,000"},
        {"id": "p6", "title": "Laptop Mini", "price": "₹39,999"},
        {"id": "p7", "title": "Laptop Pro", "price": "₹89,999"},
    ],
    "c3": [
        {"id": "p8", "title": "Earbuds S", "price": "₹1,999"},
    ]
}

@ensure_csrf_cookie
def chat_widget_template(request):
    """Optional standalone page (not required)"""
    return render(request, "chatbot/chat.html")   # not used by widget; kept for testing

@require_GET
def api_categories(request):
    """Return list of categories (JSON). If you have Category model, use it."""
    try:
        if Category is not None:
            qs = Category.objects.all()[:20]
            data = [{"id": c.id, "name": str(c)} for c in qs]
        else:
            data = SAMPLE_CATEGORIES
        return JsonResponse({"ok": True, "categories": data})
    except Exception as e:
        return JsonResponse({"ok": False, "error": str(e)}, status=500)

@require_GET
def api_products(request):
    """Return up to 5 products for ?category=<id>"""
    cat = request.GET.get("category")
    if not cat:
        return HttpResponseBadRequest("missing category param")

    try:
        if Product is not None and Category is not None:
            # try to find by primary key or slug/name
            ps = Product.objects.filter(category__id=cat)[:5]
            if not ps:
                ps = Product.objects.filter(category__name__iexact=cat)[:5]
            data = [{"id": p.id, "title": p.title, "price": str(getattr(p, 'price', ''))} for p in ps]
        else:
            data = SAMPLE_PRODUCTS.get(cat, [])[:5]
        return JsonResponse({"ok": True, "products": data})
    except Exception as e:
        return JsonResponse({"ok": False, "error": str(e)}, status=500)

@require_POST
def api_message(request):
    """Simple message endpoint (rule-based) — returns a reply string. Accepts JSON body or form data."""
    import json
    try:
        try:
            payload = json.loads(request.body.decode('utf-8'))
            text = payload.get("message", "")
        except Exception:
            text = request.POST.get("message", "")
    except Exception:
        text = ""

    text = (text or "").strip()
    # super simple responder
    if not text:
        reply = "Hello! Choose a category below to see products."
    elif "hello" in text.lower() or "hi" in text.lower():
        reply = "Hi there! Choose a category below to browse products."
    else:
        # fallback
        reply = "I can show categories and products. Try clicking a category button."
    return JsonResponse({"ok": True, "reply": reply})
