from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    path('',views.index,name="index"),
    path('signup/',views.signup,name="signup"),
    path('signin/',views.signin,name='signin'),
    # path('signout/',views.signout,name="signout"),
    path('member/',views.member,name="member"),
    path('add/',views.add,name="add"),
    path("addrec",views.addrec,name="addrec"),
    path('member/delete/<int:id>/',views.delete,name="delete"),  
    path('member/update/<int:id>/',views.update,name="update"),
    path('update/uprec/<int:id>/',views.uprec,name="uprec"),
    
    path('detail',views.admin_order_view,name="detail"),

    
    path('reset',views.reset,name="reset"),
    path('reset_password/<uidb64>/<token>/', views.reset_password, name='reset_password'),


    path('request',views.request,name="request"),
    path('',views.home1,name="home1"),

    path('profile/',views.profile,name='profile'),
    path('address/',views.address,name='address'),

    path('address/update/<int:id>/', views.update_address, name='update_address'),
    path('address/delete/<int:id>/', views.delete_address, name='delete_address'),

    path('checkout/',views.Checkout.as_view(),name='checkout'),
    path('done/',views.done,name='done'),
    path('create-checkout-session/', views.create_checkout_session, name='create_checkout_session'),

    path('activate/<uidb64>/<token>/', views.activate, name='activate'),
    path('logout/', views.logout_view, name='logout'),

    
]
