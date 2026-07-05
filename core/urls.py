from django.urls import path
from .views import (
    register, login_view,
    admin_dashboard, staff_dashboard, student_dashboard,
    student_list, home, logout_view,make_monitor,remove_monitor,
    delete_student, edit_student,admin_pending_staff,
    admin_staff, admin_departments, admin_notices,staff_add_notice,
    delete_department, edit_department,approve_staff,
    delete_staff, edit_staff,manage_subjects,staff_delete_student,
    staff_pending_students,staff_approve_student,delete_staff,delete_staff_user,
    add_notice,student_notices,staff_notices,student_profile,student_attendance,
    student_marks,staff_profile,staff_attendance,staff_marks,edit_student_profile

)

urlpatterns = [

    # 🔐 Auth
    path('register/', register, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),

    # 🏠 Home
    path('', home, name='home'),

    # 📊 Dashboards
    path('admin-dashboard/', admin_dashboard, name='admin_dashboard'),
    path('staff-dashboard/', staff_dashboard, name='staff_dashboard'),
    path('student-dashboard/', student_dashboard, name='student_dashboard'),

    # 👨‍🎓 Students
    path('students/', student_list, name='students'),
    path('edit-student/<int:id>/', edit_student, name='edit_student'),
    path('delete-student/<int:id>/', delete_student, name='delete_student'),

    # 🏢 Departments (Dashboard)
    path('dashboard/departments/', admin_departments, name='admin_departments'),
    path('edit-department/<int:id>/', edit_department, name='edit_department'),
    path('delete-department/<int:id>/', delete_department, name='delete_department'),

    # 👨‍🏫 Staff (Dashboard)
    path('dashboard/staff/', admin_staff, name='admin_staff'),
    path('edit-staff/<int:id>/', edit_staff, name='edit_staff'),
    path('delete-staff/<int:id>/', delete_staff, name='delete_staff'),
    path('staff/profile/', staff_profile, name='staff_profile'),
    path('staff/attendance/', staff_attendance, name='staff_attendance'),
    path('staff/marks/', staff_marks, name='staff_marks'),

    # 📢 Notices (Dashboard)
    path('dashboard/notices/', admin_notices, name='admin_notices'),
    path('dashboard/add-notice/', add_notice, name='add_notice'),

    # ✅ Approval System
    path('student/notices/', student_notices, name='student_notices'),
    path('staff/notices/', staff_notices, name='staff_notices'),
    path('dashboard/pending-staff/', admin_pending_staff, name='admin_pending_staff'),
    path('dashboard/approve-staff/<int:id>/', approve_staff, name='approve_staff'),
    

    #Students 

    path('student/profile/', student_profile, name='student_profile'),
    path('student/attendance/', student_attendance, name='student_attendance'),
    path('student/marks/', student_marks, name='student_marks'),
    path('student/edit-profile/', edit_student_profile, name='edit_student_profile'),
  
    path('department/<int:id>/subjects/', manage_subjects, name='manage_subjects'),

    path('staff/pending-students/', staff_pending_students, name='staff_pending_students'),
    path('staff/approve-student/<int:id>/', staff_approve_student, name='staff_approve_student'),


    path('staff/delete-student/<int:id>/', staff_delete_student, name='staff_delete_student'),
    path('dashboard/delete-staff/<int:id>/', delete_staff, name='admin_delete_staff'),

    path('make-monitor/<int:id>/', make_monitor,name='make_monitor'),

    path('remove-monitor/<int:id>/',remove_monitor, name='remove_monitor'),

    path(
    'dashboard/delete-staff-user/<int:id>/',
    delete_staff_user,
    name='delete_staff_user'
),

    path(
    'staff/add-notice/',
    staff_add_notice,
    name='staff_add_notice'
),

]

