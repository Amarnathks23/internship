from django.urls import path
from . import views

urlpatterns = [

    path('', views.index, name="index"),
    path('login/', views.login_view, name="login"),
    path('register/', views.register_view, name="register"),
    path('logout/', views.logout_view, name="logout"),
    path('dashboard/', views.user_dashboard, name="user_dashboard"),
    path('staff/dashboard/', views.admin_dashboard, name="admin_dashboard"),
    path("courses/", views.my_courses, name="my_courses"),
    path("courses/<int:id>/", views.course_detail, name="course_detail"),
    path("courses/<int:id>/enroll/", views.enroll_course, name="enroll_course"),
    path("staff/add-course/", views.add_course, name="add_course"),


]
