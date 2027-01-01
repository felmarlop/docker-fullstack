from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.permissions import IsAuthenticated

from app.commerce.models import (
    Brand,
    Product,
    Stock,
    Supplier,
)
from app.commerce.serializers import (
    BrandSerializer,
    ProductSerializer,
    StockSerializer,
    SupplierSerializer,
)
from app.commerce.views.permissions import IsStaffOrReadOnly
from app.core.pagination import DefaultPagination


class CommerceListCreateView(ListCreateAPIView):
    permission_classes = (IsAuthenticated, IsStaffOrReadOnly)
    pagination_class = DefaultPagination


class CommerceDetailView(RetrieveUpdateDestroyAPIView):
    permission_classes = (IsAuthenticated, IsStaffOrReadOnly)


class BrandListCreateView(CommerceListCreateView):
    queryset = Brand.objects.all().order_by("id")
    serializer_class = BrandSerializer


class BrandDetailView(CommerceDetailView):
    queryset = Brand.objects.all()
    serializer_class = BrandSerializer


class ProductListCreateView(CommerceListCreateView):
    queryset = Product.objects.select_related("brand").order_by("id")
    serializer_class = ProductSerializer


class ProductDetailView(CommerceDetailView):
    queryset = Product.objects.select_related("brand")
    serializer_class = ProductSerializer


class SupplierListCreateView(CommerceListCreateView):
    queryset = Supplier.objects.all().order_by("id")
    serializer_class = SupplierSerializer


class SupplierDetailView(CommerceDetailView):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer


class StockListCreateView(CommerceListCreateView):
    queryset = Stock.objects.select_related("product", "supplier").order_by("id")
    serializer_class = StockSerializer


class StockDetailView(CommerceDetailView):
    queryset = Stock.objects.select_related("product", "supplier")
    serializer_class = StockSerializer
