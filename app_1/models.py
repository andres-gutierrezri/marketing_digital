from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from django.contrib.sessions.models import Session


class CustomUser(AbstractUser):
    """
    Modelo de usuario personalizado que extiende AbstractUser de Django.
    Usa el email como nombre de usuario único para autenticación.
    """
    email = models.EmailField(
        'correo electrónico',
        unique=True,
        error_messages={
            'unique': 'Ya existe un usuario con este correo electrónico.',
        }
    )

    # Campos adicionales para el usuario
    first_name = models.CharField('nombre', max_length=150, blank=False)
    last_name = models.CharField('apellido', max_length=150, blank=False)

    # Campo para verificación de email
    email_verified = models.BooleanField('email verificado', default=False)
    email_verification_token = models.CharField(
        'token de verificación',
        max_length=100,
        blank=True,
        null=True
    )
    email_verification_sent_at = models.DateTimeField(
        'fecha de envío de verificación',
        blank=True,
        null=True
    )

    # Campos para notificaciones de login
    notify_on_login = models.BooleanField(
        'notificar al iniciar sesión',
        default=True
    )
    last_login_notification = models.DateTimeField(
        'última notificación de login',
        blank=True,
        null=True
    )

    # Campos para restablecimiento de contraseña
    password_reset_token = models.CharField(
        'token de restablecimiento de contraseña',
        max_length=100,
        blank=True,
        null=True
    )
    password_reset_sent_at = models.DateTimeField(
        'fecha de envío de restablecimiento',
        blank=True,
        null=True
    )

    # Aceptación de términos y newsletter
    terms_accepted = models.BooleanField('términos aceptados', default=False)
    newsletter_subscription = models.BooleanField(
        'suscripción al boletín',
        default=False
    )

    # Usar email como nombre de usuario
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    class Meta:
        verbose_name = 'usuario'
        verbose_name_plural = 'usuarios'
        ordering = ['-date_joined']

    def __str__(self):
        return self.email

    def get_full_name(self):
        """Retorna el nombre completo del usuario."""
        return f"{self.first_name} {self.last_name}".strip()

    def send_verification_email(self):
        """Marca que se debe enviar email de verificación."""
        self.email_verification_sent_at = timezone.now()
        self.save(update_fields=['email_verification_sent_at'])

    def verify_email(self):
        """Marca el email como verificado."""
        self.email_verified = True
        self.email_verification_token = None
        self.save(update_fields=['email_verified', 'email_verification_token'])


class UserSession(models.Model):
    """
    Modelo para rastrear sesiones activas de usuarios.
    Permite detectar múltiples sesiones simultáneas y gestionarlas.
    """
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='active_sessions',
        verbose_name='usuario'
    )
    session_key = models.CharField(
        'clave de sesión',
        max_length=40,
        unique=True
    )
    ip_address = models.GenericIPAddressField(
        'dirección IP',
        null=True,
        blank=True
    )
    user_agent = models.TextField(
        'user agent',
        blank=True
    )
    created_at = models.DateTimeField(
        'fecha de creación',
        auto_now_add=True
    )
    last_activity = models.DateTimeField(
        'última actividad',
        auto_now=True
    )

    class Meta:
        verbose_name = 'sesión de usuario'
        verbose_name_plural = 'sesiones de usuario'
        ordering = ['-last_activity']
        indexes = [
            models.Index(fields=['user', 'session_key']),
            models.Index(fields=['session_key']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.session_key[:10]}..."

    def is_valid(self):
        """Verifica si la sesión de Django aún existe y es válida."""
        try:
            session = Session.objects.get(session_key=self.session_key)
            return session.expire_date > timezone.now()
        except Session.DoesNotExist:
            return False

    def get_device_info(self):
        """Extrae información básica del dispositivo desde el user agent."""
        ua = self.user_agent.lower()

        # Detectar sistema operativo
        if 'windows' in ua:
            os_name = 'Windows'
        elif 'mac' in ua or 'macintosh' in ua:
            os_name = 'macOS'
        elif 'linux' in ua:
            os_name = 'Linux'
        elif 'android' in ua:
            os_name = 'Android'
        elif 'iphone' in ua or 'ipad' in ua:
            os_name = 'iOS'
        else:
            os_name = 'Desconocido'

        # Detectar navegador
        if 'chrome' in ua and 'edg' not in ua:
            browser = 'Chrome'
        elif 'firefox' in ua:
            browser = 'Firefox'
        elif 'safari' in ua and 'chrome' not in ua:
            browser = 'Safari'
        elif 'edg' in ua:
            browser = 'Edge'
        elif 'opera' in ua or 'opr' in ua:
            browser = 'Opera'
        else:
            browser = 'Desconocido'

        return f"{browser} en {os_name}"

    @classmethod
    def cleanup_invalid_sessions(cls, user):
        """Elimina sesiones inválidas o expiradas para un usuario."""
        sessions = cls.objects.filter(user=user)
        for session in sessions:
            if not session.is_valid():
                session.delete()


class Category(models.Model):
    """
    Modelo para categorizar los productos de ropa.
    Ejemplos: Camisetas, Pantalones, Vestidos, Zapatos, Accesorios.
    """
    name = models.CharField(
        'nombre',
        max_length=100,
        unique=True
    )
    description = models.TextField(
        'descripción',
        blank=True,
        help_text='Descripción opcional de la categoría'
    )

    class Meta:
        verbose_name = 'categoría'
        verbose_name_plural = 'categorías'
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_product_count(self):
        """Retorna el número de productos en esta categoría."""
        return self.products.filter(is_sold=False).count()


class Product(models.Model):
    """
    Modelo central para cada artículo de ropa en venta.
    Incluye información completa del producto, vendedor, y estado.
    """
    CONDITION_CHOICES = [
        ('new', 'Nuevo'),
        ('like_new', 'Usado - Como nuevo'),
        ('good', 'Usado - Buen estado'),
        ('fair', 'Usado - Estado aceptable'),
    ]

    SIZE_CHOICES = [
        ('xs', 'XS'),
        ('s', 'S'),
        ('m', 'M'),
        ('l', 'L'),
        ('xl', 'XL'),
        ('xxl', 'XXL'),
        ('28', '28'),
        ('30', '30'),
        ('32', '32'),
        ('34', '34'),
        ('36', '36'),
        ('38', '38'),
        ('40', '40'),
        ('42', '42'),
        ('44', '44'),
    ]

    name = models.CharField(
        'nombre',
        max_length=200,
        help_text='Nombre del producto'
    )
    description = models.TextField(
        'descripción',
        help_text='Descripción detallada del producto'
    )
    price = models.DecimalField(
        'precio',
        max_digits=10,
        decimal_places=2,
        help_text='Precio en la moneda local'
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='products',
        verbose_name='categoría',
        help_text='Categoría a la que pertenece el producto'
    )
    seller = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='products_for_sale',
        verbose_name='vendedor',
        help_text='Usuario que está vendiendo este producto'
    )
    image = models.ImageField(
        'imagen',
        upload_to='products/%Y/%m/%d/',
        blank=True,
        null=True,
        help_text='Imagen del producto'
    )
    condition = models.CharField(
        'condición',
        max_length=20,
        choices=CONDITION_CHOICES,
        default='new',
        help_text='Estado del producto'
    )
    size = models.CharField(
        'talla',
        max_length=10,
        choices=SIZE_CHOICES,
        help_text='Talla del producto'
    )
    is_sold = models.BooleanField(
        'vendido',
        default=False,
        help_text='Indica si el producto ya fue vendido'
    )
    created_at = models.DateTimeField(
        'fecha de creación',
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        'fecha de actualización',
        auto_now=True
    )

    class Meta:
        verbose_name = 'producto'
        verbose_name_plural = 'productos'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['category', 'is_sold']),
            models.Index(fields=['seller', 'is_sold']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return f"{self.name} - {self.get_condition_display()} - ${self.price}"

    def get_condition_badge_class(self):
        """Retorna la clase CSS de Bootstrap para el badge de condición."""
        badge_map = {
            'new': 'badge-success',
            'like_new': 'badge-info',
            'good': 'badge-primary',
            'fair': 'badge-warning',
        }
        return badge_map.get(self.condition, 'badge-secondary')

    def mark_as_sold(self):
        """Marca el producto como vendido."""
        self.is_sold = True
        self.save(update_fields=['is_sold'])


class Order(models.Model):
    """
    Modelo para gestionar las órdenes de compra.
    Relaciona un comprador con los productos que está adquiriendo.
    """
    buyer = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name='comprador',
        help_text='Usuario que realiza la compra'
    )
    total_price = models.DecimalField(
        'precio total',
        max_digits=10,
        decimal_places=2,
        help_text='Precio total de la orden'
    )
    created_at = models.DateTimeField(
        'fecha de creación',
        auto_now_add=True
    )
    is_completed = models.BooleanField(
        'completada',
        default=False,
        help_text='Indica si la orden ha sido completada'
    )
    shipping_address = models.TextField(
        'dirección de envío',
        blank=True,
        help_text='Dirección donde se enviará el pedido'
    )
    notes = models.TextField(
        'notas',
        blank=True,
        help_text='Notas adicionales sobre el pedido'
    )
    completed_at = models.DateTimeField(
        'fecha de completación',
        null=True,
        blank=True,
        help_text='Fecha en que se completó la orden'
    )

    class Meta:
        verbose_name = 'orden'
        verbose_name_plural = 'órdenes'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['buyer', 'is_completed']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        status = "Completada" if self.is_completed else "Pendiente"
        return f"Orden #{self.id} - {self.buyer.email} - {status}"

    def complete_order(self):
        """Marca la orden como completada y actualiza los productos."""
        if not self.is_completed:
            self.is_completed = True
            self.completed_at = timezone.now()
            self.save(update_fields=['is_completed', 'completed_at'])

            # Marcar todos los productos de la orden como vendidos
            for item in self.items.all():
                item.product.mark_as_sold()

    def get_items_count(self):
        """Retorna el número total de ítems en la orden."""
        return self.items.aggregate(
            total=models.Sum('quantity')
        )['total'] or 0


class OrderItem(models.Model):
    """
    Modelo para los productos individuales dentro de una orden.
    Guarda un snapshot del precio al momento de la compra.
    """
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='orden',
        help_text='Orden a la que pertenece este ítem'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='order_items',
        verbose_name='producto',
        help_text='Producto incluido en la orden'
    )
    quantity = models.PositiveIntegerField(
        'cantidad',
        default=1,
        help_text='Cantidad de unidades del producto'
    )
    price_at_purchase = models.DecimalField(
        'precio al momento de compra',
        max_digits=10,
        decimal_places=2,
        help_text='Precio del producto al momento de realizar la compra'
    )

    class Meta:
        verbose_name = 'ítem de orden'
        verbose_name_plural = 'ítems de orden'
        ordering = ['id']

    def __str__(self):
        return f"{self.quantity}x {self.product.name} - ${self.price_at_purchase}"

    def get_subtotal(self):
        """Calcula el subtotal de este ítem (cantidad × precio)."""
        return self.quantity * self.price_at_purchase

    def save(self, *args, **kwargs):
        """
        Sobrescribe save para capturar el precio actual del producto
        si no se ha especificado un precio de compra.
        """
        if not self.price_at_purchase:
            self.price_at_purchase = self.product.price
        super().save(*args, **kwargs)

