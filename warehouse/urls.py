from django.urls import path

from accounts.views import SetPasswordView, UserDetailView, UserListCreateView

from . import views

urlpatterns = [
    # Users (Admin only)
    path("users/", UserListCreateView.as_view(), name="user-list-create"),
    path("users/<int:pk>/", UserDetailView.as_view(), name="user-detail"),
    path("users/<int:pk>/set-password/", SetPasswordView.as_view(), name="user-set-password"),
    path("users/<int:pk>/reset-password/", SetPasswordView.as_view(), name="user-reset-password"),
    # Warehouse
    path("warehouse/map/", views.WarehouseMapView.as_view(), name="warehouse-map"),
    path("warehouse/locations/", views.WarehouseMapView.as_view(), name="warehouse-locations"),
    path("warehouse/pallets/load/", views.LoadPalletView.as_view(), name="pallet-load"),
    path("warehouse/load/", views.LoadPalletView.as_view(), name="warehouse-load"),
    path("warehouse/pallets/unload/", views.UnloadPalletView.as_view(), name="pallet-unload"),
    path("warehouse/unload/", views.UnloadPalletView.as_view(), name="warehouse-unload"),
    path("warehouse/pallets/<str:location>/", views.PalletDetailView.as_view(), name="pallet-detail"),
    path("warehouse/shuttle/", views.ShuttleStatusView.as_view(), name="shuttle-status"),
    path("warehouse/dashboard/", views.DashboardView.as_view(), name="dashboard"),
]
