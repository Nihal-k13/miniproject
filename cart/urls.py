from django.urls import path
from . import views

urlpatterns = [
    path('cart/', views.view_cart, name='view_cart'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='addcart'),
    path('remove-from-cart/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),

    path('add_to_wish/<int:product_id>/', views.add_to_wish, name='add_to_wish'),
    path('wishlist/', views.wishlist, name='wishlist'),
    path('remove_from_wishlist/<int:product_id>', views.remove_from_wishlist, name='remove_from_wishlist'),

    path('pluscart/', views.plus_cart, name='plus_cart'),
    path('minuscart/', views.minus_cart, name='minus_cart'),

    path('order/', views.order_view, name='order'),
    path('cancel-order/<int:order_id>/', views.cancel_order, name='cancel_order'),
    path('order-status/<int:order_id>/', views.order_status, name='order_status'),

]
 