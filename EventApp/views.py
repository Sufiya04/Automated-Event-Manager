from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.models import User
from django.contrib import messages
from .models import *
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required

# Create your views here.

def home(request):
    return render(request, 'home.html')

def about(request):
    return render(request, 'about.html')

def register(request):
    return render(request, 'register.html')

def signup(request):
    if request.method == "POST":
        username= request.POST.get("username")
        email= request.POST.get("email")
        password= request.POST.get('password')
        confirm_password= request.POST.get("confirm_password")
        role= request.POST.get("role")
        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect("signup")
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("signup")
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return redirect("signup")
        if role not in ["organizer", "participant", "volunteer"]:
            messages.error(request, "Invalid role selected")
            return redirect("signup")
        user= User.objects.create_user(
            username= username,
            email= email,
            password= password
        )
        Profile.objects.create(
            user= user,
            role= role
        )
        login(request, user)
        if role == 'organizer':
            return redirect("organizer")
        elif role == "participant":
            return redirect("participant")
        elif role == "volunteer":
            return redirect("volunteer")
    return render(request, 'signup.html')

def login_view(request):
    if request.method == "POST":
        username= request.POST.get("username")
        password= request.POST.get("password")
        user= authenticate(request, username= username, password= password)
        if user is not None:
            login(request, user)
            role= user.profile.role
            if role == "organizer":
                return redirect("organizer")
            elif role == "participant":
                return redirect("participant")
            elif role == "volunteer":
                return redirect("volunteer")
        else:
            return render(request, 'login.html', {"error": "Invalid Credentials"})
    return render(request, 'login.html')

@login_required
def organizer(request):
    return render(request, 'organizer.html')

@login_required
def participant(request):
    events= Event.objects.all()
    event_list= []
    for event in events:
        if Registration.objects.filter(
            participant= request.user,
            event= event
        ).exists():
            continue
        if event.registration_set.count() >= event.capacity:
            continue
        is_new= Notification.objects.filter(
            user= request.user,
            event= event,
            is_read= False
        ).exists()
        event_list.append({
            "event": event,
            "is_new": is_new
        })
    context= { "events": event_list }
    return render(request, "participant.html", context)

@login_required
def notifications(request):
    notifications= Notification.objects.filter(
        user= request.user
    ).order_by("-id")
    return render(request, "notification.html", {
        "notifications": notifications
    })

@login_required
def volunteer(request):
    return render(request, "volunteer.html")

@login_required
def create_event(request):
    if request.method == "POST":
        title= request.POST.get("title")
        description= request.POST.get("description")
        date= request.POST.get("date")
        time= request.POST.get("time")
        venue= request.POST.get("venue")
        capacity= request.POST.get("capacity")
        category= request.POST.get("category")
        event= Event.objects.create(
            organizer= request.user,
            title=title,
            description= description,
            date= date,
            time= time,
            venue= venue,
            capacity= capacity,
            category= category
        )
        participants= User.objects.filter(profile__role= "participant")
        for user in participants:
            print("notify", user.username)
            Notification.objects.create(
                user= user,
                event= event,
                message= f"New event '{event.title}' is available",
                is_read= False
            )
        return redirect("organizer")
    return render(request, "create_event.html")

@login_required
def event_list(request):
    events= Event.objects.all()
    return render(request, "event_list.html", {"events": events})

@login_required
def register_event(request, event_id):
    event= get_object_or_404(Event,id= event_id)
    registered= Registration.objects.filter(
        participant= request.user,
        event= event
    ).exists()
    is_full= event.registration_set.count() >= event.capacity
    if request.method == "POST":
        if not registered and not is_full:
            Registration.objects.create(
                    participant= request.user,
                    event= event
                )
            return redirect("my_registrations")
    return render(request, "registration.html", {
        "event": event,
        "registered": registered,
        "is_full": is_full
    })

@login_required
def my_registrations(request):
    registrations= Registration.objects.filter(
        participant= request.user
    )
    return render(request, "my_registration.html", {
        "registrations": registrations
    })

@login_required
def scan_qr(request):
    if request.method == "POST":
        qr_data = request.POST.get("qr_data")
        try:
            data = qr_data.split(",")
            username = data[0].split(":")[1].strip()
            event_title = data[1].split(":")[1].strip()
            registration = Registration.objects.get(
                participant__username__iexact=username,
                event__title__iexact=event_title
            )
            print("registration id:", registration.id)
            print("current value:", registration.is_attended)
            Registration.objects.filter(
                id= registration.id
            ).update(is_attended= True)
            messages.success(request, "Attendance marked successfully!")
        except Registration.DoesNotExist:
            messages.error(request, "Invalid QR Code!")
        except Exception as e:
            print("Error:", e)
            messages.error(request, "Something went wrong!")
        return redirect("scan_qr")
    return render(request, "scan_qr.html")

@login_required
def attendance(request):
    registrations= Registration.objects.all()
    return render(request, "attendance.html", {
        "registrations": registrations
    })

@login_required
def logout_view(request):
    logout(request)
    return redirect("login")