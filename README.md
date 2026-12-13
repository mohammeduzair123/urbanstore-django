# UrbanStore Django demo

**Live demo:** [urbanstore-demo.onrender.com](https://urbanstore-demo.onrender.com)

UrbanStore is a Django e-commerce project with product browsing, search and category filters, accounts, shopping carts, order history, and a cash-on-delivery demonstration checkout.

## Run locally

1. Create and activate a Python virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Run `python manage.py migrate`.
4. Run `python manage.py seed_items` to add the sample products.
5. Start the site with `python manage.py runserver`.

## Deploy a portfolio demo on Render

This repository includes a Render Blueprint in `render.yaml`. In Render, create a new Blueprint and connect this GitHub repository. The Blueprint creates a free Python web service, collects static assets, applies migrations, and seeds the sample products when the service starts.

The free service may sleep after inactivity and can take about a minute to wake. Its local database and filesystem are temporary, so demo accounts, carts, and orders can reset when Render restarts or redeploys the service. The sample catalog is recreated on startup. The site is labeled as a portfolio demo; do not enter real customer, address, or payment information. Checkout is a cash-on-delivery demonstration and does not process payment.

For a real store, use a persistent database, durable media storage, configured transactional email, real payment-provider credentials, and a paid hosting plan. Never commit secrets to this repository.
