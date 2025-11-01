/**
 * Scripts personalizados para la aplicación de E-commerce
 * Complementa los scripts de SmartAdmin v4.5.1
 */

(function($) {
    'use strict';

    // ==========================================================================
    // INICIALIZACIÓN AL CARGAR EL DOCUMENTO
    // ==========================================================================

    $(document).ready(function() {
        // Inicializar tooltips de Bootstrap
        initTooltips();

        // Inicializar popovers de Bootstrap
        initPopovers();

        // Preview de imágenes en formularios
        initImagePreview();

        // Confirmación de acciones
        initConfirmActions();

        // Animaciones de entrada
        initAnimations();

        // Filtros de productos
        initProductFilters();
    });

    // ==========================================================================
    // TOOLTIPS Y POPOVERS
    // ==========================================================================

    function initTooltips() {
        $('[data-toggle="tooltip"]').tooltip();
    }

    function initPopovers() {
        $('[data-toggle="popover"]').popover();
    }

    // ==========================================================================
    // PREVIEW DE IMÁGENES
    // ==========================================================================

    function initImagePreview() {
        $('input[type="file"][accept*="image"]').on('change', function(e) {
            const file = e.target.files[0];
            const $preview = $(this).siblings('.image-preview');

            if (file && file.type.match('image.*')) {
                const reader = new FileReader();

                reader.onload = function(event) {
                    if ($preview.length === 0) {
                        // Crear elemento de preview si no existe
                        $(e.target).after(
                            `<img src="${event.target.result}" class="image-preview img-thumbnail mt-2" alt="Preview">`
                        );
                    } else {
                        // Actualizar preview existente
                        $preview.attr('src', event.target.result);
                    }
                };

                reader.readAsDataURL(file);
            }
        });
    }

    // ==========================================================================
    // CONFIRMACIÓN DE ACCIONES
    // ==========================================================================

    function initConfirmActions() {
        // Confirmación para eliminar elementos
        $('[data-confirm]').on('click', function(e) {
            const message = $(this).data('confirm') || '¿Estás seguro de que deseas realizar esta acción?';

            if (!confirm(message)) {
                e.preventDefault();
                return false;
            }
        });

        // Confirmación para formularios de eliminación
        $('form[data-confirm-submit]').on('submit', function(e) {
            const message = $(this).data('confirm-submit') || '¿Estás seguro de que deseas continuar?';

            if (!confirm(message)) {
                e.preventDefault();
                return false;
            }
        });
    }

    // ==========================================================================
    // ANIMACIONES
    // ==========================================================================

    function initAnimations() {
        // Animar elementos al entrar en viewport
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('fade-in');
                }
            });
        });

        document.querySelectorAll('.animate-on-scroll').forEach((element) => {
            observer.observe(element);
        });
    }

    // ==========================================================================
    // FILTROS DE PRODUCTOS
    // ==========================================================================

    function initProductFilters() {
        // Limpiar filtros
        $('.clear-filters').on('click', function(e) {
            e.preventDefault();

            // Limpiar todos los campos de filtro
            $('select[name="category"]').val('');
            $('select[name="condition"]').val('');
            $('select[name="size"]').val('');
            $('input[name="search"]').val('');
            $('select[name="sort"]').val('-created_at');

            // Enviar formulario
            $(this).closest('form').submit();
        });

        // Auto-submit al cambiar filtros
        $('.auto-submit').on('change', function() {
            $(this).closest('form').submit();
        });
    }

    // ==========================================================================
    // GESTIÓN DEL CARRITO (para implementación futura)
    // ==========================================================================

    window.addToCart = function(productId) {
        // Placeholder para agregar al carrito
        console.log('Agregar al carrito producto:', productId);

        // Mostrar mensaje de éxito
        showNotification('Producto agregado al carrito', 'success');

        // Aquí iría la lógica AJAX para agregar al carrito
        // $.ajax({
        //     url: '/cart/add/',
        //     method: 'POST',
        //     data: {
        //         product_id: productId,
        //         quantity: 1,
        //         csrfmiddlewaretoken: getCookie('csrftoken')
        //     },
        //     success: function(response) {
        //         updateCartBadge(response.cart_count);
        //         showNotification('Producto agregado al carrito', 'success');
        //     },
        //     error: function(xhr) {
        //         showNotification('Error al agregar al carrito', 'danger');
        //     }
        // });
    };

    // ==========================================================================
    // NOTIFICACIONES
    // ==========================================================================

    window.showNotification = function(message, type = 'info') {
        type = type || 'info';
        const alertClass = `alert-${type}-custom`;

        const notification = $(`
            <div class="alert ${alertClass} alert-dismissible fade show" role="alert">
                ${message}
                <button type="button" class="close" data-dismiss="alert" aria-label="Close">
                    <span aria-hidden="true">&times;</span>
                </button>
            </div>
        `);

        // Agregar al contenedor de notificaciones o al body
        const $container = $('.notifications-container');
        if ($container.length) {
            $container.prepend(notification);
        } else {
            $('body').prepend(notification);
        }

        // Auto-ocultar después de 5 segundos
        setTimeout(function() {
            notification.fadeOut(function() {
                $(this).remove();
            });
        }, 5000);
    };

    // ==========================================================================
    // UTILIDADES
    // ==========================================================================

    // Obtener cookie (útil para CSRF token)
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    // Formatear precio
    window.formatPrice = function(price) {
        return new Intl.NumberFormat('es-CO', {
            style: 'currency',
            currency: 'COP',
            minimumFractionDigits: 0
        }).format(price);
    };

    // Truncar texto
    window.truncateText = function(text, maxLength) {
        if (text.length <= maxLength) {
            return text;
        }
        return text.substr(0, maxLength) + '...';
    };

    // ==========================================================================
    // BÚSQUEDA EN TIEMPO REAL
    // ==========================================================================

    let searchTimeout;
    $('.search-realtime').on('keyup', function() {
        clearTimeout(searchTimeout);
        const $input = $(this);
        const query = $input.val();

        searchTimeout = setTimeout(function() {
            if (query.length >= 3 || query.length === 0) {
                $input.closest('form').submit();
            }
        }, 500);
    });

    // ==========================================================================
    // CONTADOR DE CARACTERES
    // ==========================================================================

    $('textarea[maxlength]').each(function() {
        const $textarea = $(this);
        const maxLength = $textarea.attr('maxlength');
        const $counter = $(`<small class="form-text text-muted">0 / ${maxLength} caracteres</small>`);

        $textarea.after($counter);

        $textarea.on('input', function() {
            const currentLength = $(this).val().length;
            $counter.text(`${currentLength} / ${maxLength} caracteres`);
        });
    });

    // ==========================================================================
    // VALIDACIÓN DE FORMULARIOS
    // ==========================================================================

    $('form[data-validate]').on('submit', function(e) {
        const $form = $(this);
        let isValid = true;

        // Validar campos requeridos
        $form.find('[required]').each(function() {
            const $field = $(this);

            if (!$field.val() || $field.val().trim() === '') {
                isValid = false;
                $field.addClass('is-invalid');

                if (!$field.siblings('.invalid-feedback').length) {
                    $field.after('<div class="invalid-feedback">Este campo es obligatorio</div>');
                }
            } else {
                $field.removeClass('is-invalid');
            }
        });

        if (!isValid) {
            e.preventDefault();
            showNotification('Por favor completa todos los campos obligatorios', 'danger');
            return false;
        }
    });

    // Limpiar validación al escribir
    $('input, textarea, select').on('input change', function() {
        $(this).removeClass('is-invalid');
    });

    // ==========================================================================
    // VISTA RÁPIDA DE PRODUCTO (Modal)
    // ==========================================================================

    $('.product-quick-view').on('click', function(e) {
        e.preventDefault();
        const productId = $(this).data('product-id');

        // Placeholder para vista rápida
        // Aquí iría una llamada AJAX para cargar los detalles del producto en un modal
        console.log('Vista rápida del producto:', productId);
    });

    // ==========================================================================
    // FAVORITOS (para implementación futura)
    // ==========================================================================

    $('.toggle-favorite').on('click', function(e) {
        e.preventDefault();
        const $btn = $(this);
        const productId = $btn.data('product-id');

        // Placeholder para favoritos
        $btn.toggleClass('active');

        if ($btn.hasClass('active')) {
            showNotification('Agregado a favoritos', 'success');
        } else {
            showNotification('Eliminado de favoritos', 'info');
        }

        // Aquí iría la lógica AJAX para gestionar favoritos
    });

    // ==========================================================================
    // INICIALIZACIÓN DE DATATABLES (si está disponible)
    // ==========================================================================

    if (typeof $.fn.DataTable !== 'undefined') {
        $('.datatable-products').DataTable({
            language: {
                url: '//cdn.datatables.net/plug-ins/1.11.5/i18n/es-ES.json'
            },
            pageLength: 10,
            responsive: true,
            order: [[0, 'desc']]
        });
    }

})(jQuery);