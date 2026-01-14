from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from .models import User, OTP


def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        password2 = request.POST.get("password2", "")

        if not all([username, email, password, password2]):
            messages.error(request, "All fields are required.")
            return render(request, "accounts/register.html")

        if password != password2:
            messages.error(request, "Passwords do not match.")
            return render(request, "accounts/register.html")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return render(request, "accounts/register.html")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return render(request, "accounts/register.html")

        user = User.objects.create_user(username=username, email=email, password=password)
        user.is_active = False
        user.save()

        code = OTP.generate()
        OTP.objects.create(user=user, code=code)

        send_mail(
            'LuxeBook - Your OTP Code',
            f'Hello {username},\n\nYour OTP is: {code}\nValid for 5 minutes.\n\nThank you!',
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )

        messages.success(request, "OTP sent to your email.")
        return redirect('verify_otp', user_id=user.id)

    return render(request, "accounts/register.html")


def verify_otp_view(request, user_id):
    user = get_object_or_404(User, id=user_id)

    if request.method == "POST":
        otp_input = request.POST.get("otp", "").strip()

        try:
            otp_entry = OTP.objects.filter(user=user).latest('created_at')
        except OTP.DoesNotExist:
            messages.error(request, "No OTP found.")
            return render(request, "accounts/verify_otp.html", {"user_id": user_id})

        if otp_entry.code == otp_input and not otp_entry.is_expired():
            user.is_active = True
            user.save()
            otp_entry.delete()
            login(request, user)
            messages.success(request, f"Welcome, {user.username}! Account verified.")
            return redirect('hotel_list')

        messages.error(request, "Invalid or expired OTP.")

    return render(request, "accounts/verify_otp.html", {"user_id": user_id})


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_active:
                login(request, user)
                messages.success(request, f"Welcome back, {user.username}!")
                return redirect('hotel_list')
            else:
                messages.error(request, "Account not verified. Please check your email.")
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, "accounts/login.html")


def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('home')  # Go to login page