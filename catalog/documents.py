from django_elasticsearch_dsl import Document, Index, fields
from django_elasticsearch_dsl.registries import registry
from .models import Product

products_index = Index('products')
products_index.settings(number_of_shards=1, number_of_replicas=0)

@registry.register_document
class ProductDocument(Document):
    id = fields.IntegerField(attr='id')

    class Index:
        name = 'products'

    class Django:
        model = Product
        fields = ['title', 'description', 'price']
