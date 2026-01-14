from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Booking


@login_required
def payment_page(request, booking_id):
    booking = get_object_or_404(
        Booking,
        id=booking_id,
        user=request.user,
        status='pending'
    )

    if request.method == "POST":
        # Simulate successful payment
        booking.status = 'confirmed'
        booking.save()
        messages.success(request, "Payment successful! Your booking is now confirmed.")
        return redirect('my_bookings')

    return render(request, 'bookings/payment.html', {'booking': booking})


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'bookings/my_bookings.html', {'bookings': bookings})