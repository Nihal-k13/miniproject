from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    path('product/',views.product,name="product"),
    path('about',views.about,name="about"),
    path('addpro',views.addpro,name="addpro"),
    path('list',views.list,name="list"),
    path('list/delete/<int:id>/',views.delete,name="delete"),
    path('product/updatepro/<int:id>/', views.updatepro, name='updatepro'),
    path('viewpro/<int:id>',views.viewpro,name="viewpro"),
    path('add_category/', views.add_category, name='add_category'),
    path('category/<int:category_id>/', views.CategoryView.as_view(), name='category'),



    path('search/',views.search,name='search'),
 
]
