from django.apps import AppConfig

class ProductsConfig(AppConfig):
    ##auto genrating id for each product 
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'products'
