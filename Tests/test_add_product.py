import stripe

# Définir la clé d'API Stripe
stripe.api_key = "sk_test_51NTVORL2RjdHAMbu8jh8pWtvXjjbm0S2Y5ENzf2GSrtvdCVRplXFgbZVUHLkNCI7fG3jMNtW07hnogf7bcRcllHg00mK4Uyaaa"

try:
    # Créer un produit avec des données de prix par défaut
    product = stripe.Product.create(
        name="CaCa Mou",
        description="Description du produit",
        default_price_data={
            "currency": "eur",
            "unit_amount": 50000,
        }
    )

    print("Produit créé avec succès:", product)


    print(product.default_price, product.id, product.name)

except stripe.error.StripeError as e:
    print("Une erreur Stripe s'est produite:", e)
