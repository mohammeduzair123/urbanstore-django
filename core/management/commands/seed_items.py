
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from core.models import Item


# Product data:
# (title, category, price, discount_price, label, image file)

PRODUCTS = [
    ("Classic White Shirt", "S", "29.99", "24.99", "P", "Classic_White_Shirt.jpg"),
    ("Slim Fit Oxford Shirt", "S", "39.99", None, "S", "Slim_Fit_Oxford_Shirt.webp"),
    ("Striped Casual Shirt", "S", "34.50", "27.50", "D", "Striped_Casual_Shirt.jpg"),
    ("Linen Summer Shirt", "S", "44.00", None, "P", "Linen_Summer_Shirt.jpg"),

    ("Performance Running Tee", "SW", "24.99", "19.99", "D", "Performance_Running_Tee.avif"),
    ("Training Shorts", "SW", "27.00", None, "S", "Training_Shorts.avif"),
    ("Yoga Leggings", "SW", "35.00", "29.00", "P", "Yoga_Leggings.jpg"),
    ("Dry-Fit Hoodie", "SW", "49.99", None, "S", "Dry-Fit_Hoodie.jpg"),

    ("Waterproof Rain Jacket", "OW", "89.99", "74.99", "D", "Waterproof_Rain_Jacket.avif"),
    ("Wool Winter Coat", "OW", "129.00", None, "P", "Wool_Winter_Coat.avif"),
    ("Light Bomber Jacket", "OW", "79.50", "64.50", "S", "light_bomber_jacket.webp"),
    ("Quilted Puffer Vest", "OW", "59.00", None, "P", "puffer_jacket.jpg"),
]


class Command(BaseCommand):

    help = "Create demo products using the committed product photos."

    def handle(self, *args, **options):

        created = 0

        for title, category, price, discount, label, image_file in PRODUCTS:

            slug = slugify(title)
            image_path = f"products/{image_file}"
            item, item_created = Item.objects.get_or_create(
                slug=slug,
                defaults={
                    "title": title,
                    "category": category,
                    "label": label,
                    "price": Decimal(price),
                    "discount_price": (
                        Decimal(discount) if discount else None
                    ),
                    "description": (
                        f"{title}: made from quality materials, "
                        "built for everyday comfort and durability. "
                        "Machine washable and available in multiple sizes."
                    ),
                    "image": image_path,
                },
            )

            # Refresh existing demo rows so deployments replace placeholders
            # with the committed product photos too.
            if not item_created and item.image.name != image_path:
                item.image = image_path
                item.save(update_fields=["image"])

            created += int(item_created)

        self.stdout.write(
            self.style.SUCCESS(
                f"Created {created} demo item(s)."
            )
        )

