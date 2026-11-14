
from decimal import Decimal
from io import BytesIO

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from PIL import Image, ImageDraw, ImageFont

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


CATEGORY_COLORS = {
    "S": (52, 152, 219),
    "SW": (39, 174, 96),
    "OW": (142, 68, 173),
}


def make_placeholder(title, color, size=600):

    image = Image.new("RGB", (size, size), color)
    draw = ImageDraw.Draw(image)

    font = ImageFont.load_default(size=38)

    # Word wrapping
    words = title.split()
    lines = []
    line = ""

    for word in words:
        trial = f"{line} {word}".strip()

        if draw.textlength(trial, font=font) > size - 80 and line:
            lines.append(line)
            line = word
        else:
            line = trial

    lines.append(line)

    line_height = 50
    y = (size - line_height * len(lines)) // 2

    for text in lines:
        width = draw.textlength(text, font=font)

        draw.text(
            ((size - width) / 2, y),
            text,
            fill="white",
            font=font
        )

        y += line_height

    buffer = BytesIO()

    image.save(buffer, format="JPEG", quality=85)

    return ContentFile(buffer.getvalue())


class Command(BaseCommand):

    help = "Create demo products with generated placeholder images."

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

            item.image.save(
                f"{slug}.jpg",
                make_placeholder(
                    title,
                    CATEGORY_COLORS[category]
                ),
                save=False
            )

            item.save()

            created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Created {created} demo item(s)."
            )
        )
