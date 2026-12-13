
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from core.models import Item


# Product data:
# (title, category, price, discount_price, label)

PRODUCTS = [
    ("Classic White Shirt", "S", "29.99", "24.99", "P"),
    ("Slim Fit Oxford Shirt", "S", "39.99", None, "S"),
    ("Striped Casual Shirt", "S", "34.50", "27.50", "D"),
    ("Linen Summer Shirt", "S", "44.00", None, "P"),

    ("Performance Running Tee", "SW", "24.99", "19.99", "D"),
    ("Training Shorts", "SW", "27.00", None, "S"),
    ("Yoga Leggings", "SW", "35.00", "29.00", "P"),
    ("Dry-Fit Hoodie", "SW", "49.99", None, "S"),

    ("Waterproof Rain Jacket", "OW", "89.99", "74.99", "D"),
    ("Wool Winter Coat", "OW", "129.00", None, "P"),
    ("Light Bomber Jacket", "OW", "79.50", "64.50", "S"),
    ("Quilted Puffer Vest", "OW", "59.00", None, "P"),
]


class Command(BaseCommand):

    help = "Create demo products using the committed product photos."

    def handle(self, *args, **options):

        created = 0

        for title, category, price, discount, label in PRODUCTS:

            slug = slugify(title)

            # Prevent duplicate products
            if Item.objects.filter(slug=slug).exists():
                continue

            item = Item(
                title=title,
                slug=slug,
                category=category,
                label=label,
                price=Decimal(price),
                discount_price=(
                    Decimal(discount) if discount else None
                ),
                description=(
                    f"{title}: made from quality materials, "
                    "built for everyday comfort and durability. "
                    "Machine washable and available in multiple sizes."
                ),
            )

            # Each slug has a matching committed file in media_root/products.
            # Referencing it directly keeps Render's ephemeral demo file system
            # from generating duplicate uploads on every service restart.
            item.image = f"products/{slug}.jpg"

            item.save()

            created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Created {created} demo item(s)."
            )
        )
