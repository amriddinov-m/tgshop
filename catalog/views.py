from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Category, Product
from .permissions import IsAdminOrReadOnly
from .serializers import CategorySerializer, ProductSerializer
from .documents import ProductDocument


class CategoryViewSet(viewsets.ModelViewSet):
    """
       ViewSet для категорий товаров

       Доступно чтение (GET) для всех пользователей
       Создание/редактирование/удаление (POST, PUT, DELETE) доступно только админам
    """
    queryset = Category.objects.all().order_by('id')
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]


class ProductViewSet(viewsets.ModelViewSet):
    """
        ViewSet для товаров

        Доступно чтение (GET) для всех пользователей
        Создание/редактирование/удаление (POST, PUT, DELETE) доступно только админам
        Поддерживает поиск через Elasticsearch по title и description
    """
    queryset = Product.objects.select_related('category').all().order_by('-created_at')
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]

    @action(detail=False, methods=['get'], url_path='search')
    def search(self, request):
        """
            Поиск товаров через Elasticsearch.

            Пример: /api/products/search/?q=iphone

            Выполняется multi_match-запрос по полям title и description
            Возвращает список подходящих товаров.
        """
        q = request.query_params.get('q', '')
        if not q:
            return Response({'detail': 'q param is required'}, status=status.HTTP_400_BAD_REQUEST)
        s = ProductDocument.search().query('multi_match', query=q, fields=['title^2', 'description'])
        s = s[:50]
        results = s.execute()
        product_ids = [hit.id for hit in results]
        qs = Product.objects.filter(id__in=product_ids)
        data = ProductSerializer(qs, many=True, context={'request': request}).data
        return Response({'count': len(data), 'results': data})
