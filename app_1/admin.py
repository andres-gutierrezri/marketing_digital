"""
Configuración del panel de administración de Django.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, UserSession, Category, Product, Order, OrderItem


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Configuración del panel de administración para CustomUser."""

    model = CustomUser
    list_display = [
        'email',
        'first_name',
        'last_name',
        'email_verified',
        'is_staff',
        'is_active',
        'date_joined'
    ]
    list_filter = [
        'is_staff',
        'is_active',
        'email_verified',
        'date_joined'
    ]
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Información personal', {
            'fields': ('first_name', 'last_name', 'username')
        }),
        ('Verificación', {
            'fields': (
                'email_verified',
                'email_verification_token',
                'email_verification_sent_at'
            )
        }),
        ('Restablecimiento de Contraseña', {
            'fields': (
                'password_reset_token',
                'password_reset_sent_at'
            ),
            'classes': ('collapse',)  # Colapsar por defecto
        }),
        ('Preferencias', {
            'fields': ('notify_on_login', 'newsletter_subscription')
        }),
        ('Términos', {
            'fields': ('terms_accepted',)
        }),
        ('Permisos', {
            'fields': (
                'is_active',
                'is_staff',
                'is_superuser',
                'groups',
                'user_permissions'
            ),
        }),
        ('Fechas importantes', {
            'fields': ('last_login', 'date_joined')
        }),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email',
                'first_name',
                'last_name',
                'password1',
                'password2',
                'is_staff',
                'is_active'
            ),
        }),
    )
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    readonly_fields = ('date_joined', 'last_login')


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    """Configuración del panel de administración para UserSession."""

    list_display = [
        'user',
        'session_key_short',
        'ip_address',
        'device_info',
        'created_at',
        'last_activity',
        'is_valid'
    ]
    list_filter = ['created_at', 'last_activity']
    search_fields = ['user__email', 'session_key', 'ip_address']
    readonly_fields = [
        'user',
        'session_key',
        'ip_address',
        'user_agent',
        'created_at',
        'last_activity'
    ]
    ordering = ['-last_activity']

    def session_key_short(self, obj):
        """Muestra una versión corta de la clave de sesión."""
        return f"{obj.session_key[:10]}..."
    session_key_short.short_description = 'Sesión'

    def device_info(self, obj):
        """Muestra información del dispositivo."""
        return obj.get_device_info()
    device_info.short_description = 'Dispositivo'

    def has_add_permission(self, request):
        """No permitir agregar sesiones manualmente."""
        return False


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Configuración del panel de administración para Category."""

    list_display = ['name', 'product_count', 'description']
    search_fields = ['name', 'description']
    ordering = ['name']

    def product_count(self, obj):
        """Muestra el número de productos disponibles en la categoría."""
        return obj.get_product_count()
    product_count.short_description = 'Productos Disponibles'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Configuración del panel de administración para Product."""

    list_display = [
        'name',
        'category',
        'seller',
        'price',
        'condition',
        'size',
        'is_sold',
        'created_at'
    ]
    list_filter = [
        'is_sold',
        'condition',
        'category',
        'size',
        'created_at'
    ]
    search_fields = ['name', 'description', 'seller__email']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

    fieldsets = (
        ('Información Básica', {
            'fields': ('name', 'description', 'price', 'category')
        }),
        ('Detalles del Producto', {
            'fields': ('condition', 'size', 'image')
        }),
        ('Vendedor', {
            'fields': ('seller',)
        }),
        ('Estado', {
            'fields': ('is_sold',)
        }),
        ('Fechas', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_queryset(self, request):
        """Optimiza la consulta con select_related."""
        qs = super().get_queryset(request)
        return qs.select_related('category', 'seller')


class OrderItemInline(admin.TabularInline):
    """Inline para mostrar items de la orden dentro de Order."""
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'quantity', 'price_at_purchase', 'subtotal']
    can_delete = False

    def subtotal(self, obj):
        """Calcula el subtotal del item."""
        if obj.pk:
            return f"${obj.get_subtotal():.2f}"
        return "$0.00"
    subtotal.short_description = 'Subtotal'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Configuración del panel de administración para Order."""

    list_display = [
        'id',
        'buyer',
        'total_price',
        'items_count',
        'is_completed',
        'created_at',
        'completed_at'
    ]
    list_filter = ['is_completed', 'created_at', 'completed_at']
    search_fields = ['buyer__email', 'notes']
    readonly_fields = ['created_at', 'completed_at']
    ordering = ['-created_at']
    inlines = [OrderItemInline]

    fieldsets = (
        ('Información de la Orden', {
            'fields': ('buyer', 'total_price', 'is_completed')
        }),
        ('Detalles de Envío', {
            'fields': ('shipping_address', 'notes')
        }),
        ('Fechas', {
            'fields': ('created_at', 'completed_at'),
            'classes': ('collapse',)
        }),
    )

    def items_count(self, obj):
        """Muestra el número total de ítems en la orden."""
        return obj.get_items_count()
    items_count.short_description = 'Total Ítems'

    def get_queryset(self, request):
        """Optimiza la consulta con select_related y prefetch_related."""
        qs = super().get_queryset(request)
        return qs.select_related('buyer').prefetch_related('items')


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """Configuración del panel de administración para OrderItem."""

    list_display = [
        'order',
        'product',
        'quantity',
        'price_at_purchase',
        'subtotal_display'
    ]
    list_filter = ['order__is_completed', 'order__created_at']
    search_fields = ['order__id', 'product__name']
    readonly_fields = ['order', 'product', 'price_at_purchase']
    ordering = ['-order__created_at']

    def subtotal_display(self, obj):
        """Muestra el subtotal formateado."""
        return f"${obj.get_subtotal():.2f}"
    subtotal_display.short_description = 'Subtotal'

    def get_queryset(self, request):
        """Optimiza la consulta con select_related."""
        qs = super().get_queryset(request)
        return qs.select_related('order', 'product', 'order__buyer')

    def has_add_permission(self, request):
        """No permitir agregar items de orden manualmente desde aquí."""
        return False

