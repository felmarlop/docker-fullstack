from django.urls import path

from app.commerce import views

urlpatterns = [
    path("brands/", views.BrandListCreateView.as_view(), name="brand-list"),
    path("brands/<int:pk>/", views.BrandDetailView.as_view(), name="brand-detail"),
    path("products/", views.ProductListCreateView.as_view(), name="product-list"),
    path(
        "products/<int:pk>/",
        views.ProductDetailView.as_view(),
        name="product-detail",
    ),
    path("suppliers/", views.SupplierListCreateView.as_view(), name="supplier-list"),
    path(
        "suppliers/<int:pk>/",
        views.SupplierDetailView.as_view(),
        name="supplier-detail",
    ),
    path("stocks/", views.StockListCreateView.as_view(), name="stock-list"),
    path("stocks/<int:pk>/", views.StockDetailView.as_view(), name="stock-detail"),
]
