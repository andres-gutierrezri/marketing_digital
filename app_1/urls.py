"""
Configuración de URLs para la aplicación app_1.
"""
from django.urls import path
from . import views

urlpatterns = [
    # Autenticación
    path('', views.page_login, name='page_login'),
    path('login/', views.page_login, name='login'),
    path('register/', views.page_register, name='page_register'),
    path('logout/', views.user_logout, name='logout'),

    # Verificación de email
    path('verify-email/<str:token>/', views.verify_email, name='verify_email'),

    # Restablecimiento de contraseña
    path('password-reset/', views.password_reset_request, name='password_reset_request'),
    path('password-reset-confirm/<str:token>/', views.password_reset_confirm, name='password_reset_confirm'),

    # Dashboard (protegido)
    path('dashboard/', views.dashboard, name='dashboard'),

    # Gestión de sesiones
    path('terminate-session/<str:session_key>/', views.terminate_session, name='terminate_session'),

    # ========================================================================
    # E-COMMERCE ROUTES
    # ========================================================================

    # Dashboard de E-commerce
    path('ecommerce/dashboard/', views.DashboardView.as_view(), name='ecommerce_dashboard'),

    # Productos
    path('products/', views.ProductListView.as_view(), name='product_list'),
    path('product/<int:pk>/', views.ProductDetailView.as_view(), name='product_detail'),
    path('product/create/', views.ProductCreateView.as_view(), name='product_create'),

    # Perfil de usuario
    path('profile/', views.UserProfileView.as_view(), name='user_profile'),
]