from django.urls import path
from . import views

urlpatterns = [
    path('', views.hotel_list, name='hotel_list'),
    path('<int:hotel_id>/', views.hotel_detail, name='hotel_detail'),
    path('<int:hotel_id>/review/', views.add_review, name='add_review'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
]