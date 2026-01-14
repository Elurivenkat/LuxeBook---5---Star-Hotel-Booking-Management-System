from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Hotel, City, RoomType, Review
from bookings.models import Booking
from datetime import datetime


@login_required
def hotel_list(request):
    city_id = request.GET.get('city')
    hotels = Hotel.objects.all()
    if city_id:
        hotels = hotels.filter(city_id=city_id)
    cities = City.objects.all()
    return render(request, 'hotels/hotel_list.html', {
        'hotels': hotels,
        'cities': cities
    })


@login_required
def hotel_detail(request, hotel_id):
    hotel = get_object_or_404(Hotel, id=hotel_id)
    reviews = Review.objects.filter(hotel=hotel).order_by('-created_at')
    room_types = RoomType.objects.filter(hotel=hotel)

    if request.method == "POST":
        room_type_id = request.POST.get('room_type')
        check_in = request.POST.get('check_in')
        check_out = request.POST.get('check_out')
        guests = request.POST.get('guests', 1)

        if not all([room_type_id, check_in, check_out]):
            messages.error(request, "Please fill all fields.")
            return redirect('hotel_detail', hotel_id=hotel.id)

        room_type = get_object_or_404(RoomType, id=room_type_id)

        try:
            check_in_date = datetime.strptime(check_in, '%Y-%m-%d').date()
            check_out_date = datetime.strptime(check_out, '%Y-%m-%d').date()
        except ValueError:
            messages.error(request, "Invalid date format.")
            return redirect('hotel_detail', hotel_id=hotel.id)

        if check_out_date <= check_in_date:
            messages.error(request, "Check-out must be after check-in.")
            return redirect('hotel_detail', hotel_id=hotel.id)

        nights = (check_out_date - check_in_date).days
        total_price = nights * room_type.price

        Booking.objects.create(
            user=request.user,
            room_type=room_type,
            check_in=check_in,
            check_out=check_out,
            guests=guests,
            total_price=total_price,
            status='confirmed'
        )

        messages.success(request, f"Booking confirmed! Total: ₹{total_price}")
        return redirect('my_bookings')

    return render(request, 'hotels/hotel_detail.html', {
        'hotel': hotel,
        'reviews': reviews,
        'room_types': room_types
    })


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'bookings/my_bookings.html', {'bookings': bookings})


@login_required
def add_review(request, hotel_id):
    hotel = get_object_or_404(Hotel, id=hotel_id)
    if request.method == "POST":
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')

        if rating and comment:
            Review.objects.create(
                hotel=hotel,
                user=request.user,
                rating=rating,
                comment=comment
            )
            messages.success(request, "Thank you for your review!")
        else:
            messages.error(request, "Please provide both rating and comment.")

        return redirect('hotel_detail', hotel_id=hotel.id)

    return redirect('hotel_detail', hotel_id=hotel.id)