import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "greatkart.settings")
django.setup()

from orders.models import Order

for o in Order.objects.filter(order_number__in=["", None]):
    base = o.created_at.strftime("%Y%m%d") if o.created_at else "20261208"
    o.order_number = f"{base}{o.id}"
    o.save(update_fields=["order_number"])

print("Old order numbers updated successfully!")