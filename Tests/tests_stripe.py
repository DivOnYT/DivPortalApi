import stripe

# Définir la clé d'API Stripe
stripe.api_key = "sk_test_51NTVORL2RjdHAMbu8jh8pWtvXjjbm0S2Y5ENzf2GSrtvdCVRplXFgbZVUHLkNCI7fG3jMNtW07hnogf7bcRcllHg00mK4Uyaaa"

try:
    # Récupérer tous les produits
    products = stripe.Product.list()

    # Afficher les produits
    for product in products:
        print("ID:", product.id)
        print("Nom:", product.name)
        print("Description:", product.description)
        print("Prix:", stripe.Price.retrieve(product.default_price).unit_amount / 100)  # Convertir le prix en centimes en dollars
        print("=============================")

except stripe.error.StripeError as e:
    print("Une erreur Stripe s'est produite:", e)
