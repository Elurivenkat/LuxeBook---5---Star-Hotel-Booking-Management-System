
from django.urls import path
from . import views

urlpatterns = [
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('payment/<int:booking_id>/', views.payment_page, name='payment_page'),
]