from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import Course, Enrollment

def index(request):
    return render(request, "index.html")

def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is None:
            messages.error(request, "Invalid username or password")
            return redirect('login')

        login(request, user)

        # redirect based on role
        if user.is_staff:
            return redirect('admin_dashboard')

        return redirect('user_dashboard')

    return render(request, "login.html")


def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm = request.POST.get("confirm")

        if password != confirm:
            messages.error(request, "Passwords do not match")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, "Account created successfully. Please login.")
        return redirect('login')

    return render(request, "register.html")

def logout_view(request):
    logout(request)
    return redirect('index')


@login_required
def admin_dashboard(request):

    if not request.user.is_staff:
        return redirect("user_dashboard")  # prevent normal users access

    total_users = User.objects.count()
    total_courses = Course.objects.count()
    total_enrollments = Enrollment.objects.count()

    courses = Course.objects.all()
    enrollments = Enrollment.objects.select_related("user", "course")

    users = User.objects.all().order_by("username")

    return render(request, "admin_dashboard.html", {
        "total_users": total_users,
        "total_courses": total_courses,
        "total_enrollments": total_enrollments,
        "courses": courses,
        "enrollments": enrollments,
        "users": users
    })


@login_required
def user_dashboard(request):
    courses = Course.objects.all()  
    return render(request, "user_dashboard.html", {
        "courses": courses
    })


@login_required
def add_course(request):

    if not request.user.is_staff:
        return redirect("user_dashboard")

    if request.method == "POST":
        title = request.POST.get("title")
        code = request.POST.get("code")
        description = request.POST.get("description")
        instructor = request.POST.get("instructor")
        duration = request.POST.get("duration")

        Course.objects.create(
            title=title,
            code=code,
            description=description,
            instructor=instructor,
            duration=duration
        )

        messages.success(request, "Course added successfully.")
        return redirect("admin_dashboard")

    return render(request, "add_course.html")



@login_required
def my_courses(request):
    enrolled_courses = Enrollment.objects.filter(
        user=request.user
    ).select_related("course")

    return render(request, "my_courses.html", {
        "enrollments": enrolled_courses
    })


from .models import Enrollment

@login_required
def course_detail(request, id):
    course = Course.objects.get(id=id)

    is_enrolled = Enrollment.objects.filter(
        user=request.user,
        course=course
    ).exists()

    return render(request, "course_detail.html", {
        "course": course,
        "is_enrolled": is_enrolled
    })


@login_required
def enroll_course(request, id):
    course = Course.objects.get(id=id)


    existing = Enrollment.objects.filter(
        user=request.user,
        course=course
    ).first()

    if existing:
        messages.info(request, "You are already enrolled in this course.")
        return redirect("my_courses")

    Enrollment.objects.create(
        user=request.user,
        course=course
    )

    messages.success(request, "Course enrolled successfully.")
    return redirect("my_courses")