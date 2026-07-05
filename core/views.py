from django.shortcuts import render, redirect
from .models import User, Student, Staff, Department ,Attendance,Subject
from django.contrib.auth.hashers import make_password

from django.contrib.auth.hashers import make_password
from django.shortcuts import render, redirect
from .models import User, Student, Staff, Department


def register(request):
    if request.method == "POST":

        username = request.POST.get('username')
        password = request.POST.get('password')
        role = request.POST.get('role')
        dept_id = request.POST.get('department')

        # 🔴 VALIDATION
        if not username or not password:
            return render(request, 'register.html', {
                'error': 'Username and Password are required',
                'departments': Department.objects.all()
            })

        if User.objects.filter(username=username).exists():
            return render(request, 'register.html', {
                'error': 'Username already exists',
                'departments': Department.objects.all()
            })

        dept = Department.objects.get(id=dept_id)

        user = User.objects.create(
            username=username,
            password=make_password(password),
            role=role,
            is_approved=False if role != 'admin' else True
        )

        # STUDENT
        if role == 'student':

            age = request.POST.get('age')
            phone = request.POST.get('phone')

            if not age or not phone:
                return render(request, 'register.html', {
                    'error': 'Age and Phone are required for students',
                    'departments': Department.objects.all()
                })

            Student.objects.create(
                user=user,
                department=dept,
                roll_no=f"STU{Student.objects.count()+1}",
                age=age,
                phone=phone,
                email=request.POST.get('email'),
                father_name=request.POST.get('father_name'),
                mother_name=request.POST.get('mother_name'),
                address=request.POST.get('address')
            )

        # STAFF
        elif role == 'staff':

            degree = request.POST.get('degree')

            if not degree:
                return render(request, 'register.html', {
                    'error': 'Degree is required for staff',
                    'departments': Department.objects.all()
                })

            Staff.objects.create(
                user=user,
                department=dept,
                phone=request.POST.get('staff_phone'),
                email=request.POST.get('staff_email'),
                degree=degree,
                experience=request.POST.get('experience'),
                address=request.POST.get('staff_address')  
            )

        return redirect('login')

    return render(request, 'register.html', {
        'departments': Department.objects.all()
    })


from django.contrib.auth import authenticate, login

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login

from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required


from django.contrib.auth import authenticate, login

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None:

            # 🔥 ROLE BASED APPROVAL CHECK

            if user.role == 'student' and not user.is_approved:
                return HttpResponse("Waiting for staff approval")

            if user.role == 'staff' and not user.is_approved:
                return HttpResponse("Waiting for admin approval")

            login(request, user)

            # 🔀 REDIRECT BASED ON ROLE
            if user.role == 'admin':
                return redirect('admin_dashboard')
            elif user.role == 'staff':
                return redirect('staff_dashboard')
            else:
                return redirect('student_dashboard')

        else:
            return HttpResponse("Invalid credentials")

    return render(request, 'login.html')
            
from django.db.models import Count, Q
import json

def admin_dashboard(request):
    students_count = Student.objects.filter(user__is_approved=True).count()
    staff_count = Staff.objects.filter(user__is_approved=True).count()
    department_count = Department.objects.count()
    user_count = User.objects.filter(
    is_approved=True,
    role__in=['student', 'staff']
).count()

    data = Department.objects.annotate(
        total=Count('student', filter=Q(student__user__is_approved=True))
    )

    labels = [d.name for d in data]
    values = [d.total for d in data]

    context = {
        'students_count': students_count,
        'staff_count': staff_count,
        'department_count': department_count,
        'user_count': user_count,
        'labels': json.dumps(labels),
        'data': json.dumps(values),
    }

    return render(request, 'admin_dashboard.html', context)

from django.shortcuts import get_object_or_404
from .models import Staff, Student, Notice

@login_required
def staff_dashboard(request):

    if not request.user.is_approved:
     return HttpResponse("Waiting for Admin Approval")

    staff = get_object_or_404(Staff, user=request.user)

    students = Student.objects.filter(
    department=staff.department,
    user__is_approved=True
)

    total_students = students.count()
    total_notices = Notice.objects.filter().count()

    return render(request, 'staff_dashboard.html', {
        'students': students,
        'total_students': total_students,
        'department': staff.department.name,
        'total_notices': total_notices
    })

from django.db.models import Q
from .models import Student, Department

from django.db.models import Q

def student_list(request):
    q = request.GET.get('q', '')
    dept = request.GET.get('dept', '')

    students = Student.objects.select_related('user', 'department').filter(user__is_approved=True)

    # 🔥 UPDATED SEARCH (THIS IS THE ONLY CHANGE)
    if q:
        students = students.filter(
            Q(user__username__icontains=q) |
            Q(roll_no__icontains=q)
        )

    if dept:
        students = students.filter(department__id=dept)

    departments = Department.objects.all()

    return render(request, 'student_list.html', {
        'students': students,
        'departments': departments,
        'q': q,
        'selected_dept': dept
    })


def home(request):
    return render(request, 'home.html')

from django.contrib.auth import logout

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def delete_student(request, id):
    if not request.user.is_superuser:
        return redirect('home')  # ❌ block access

    student = Student.objects.get(id=id)
    student.user.delete()
    return redirect('students')

@login_required
def edit_student(request, id):
    if not request.user.is_superuser:
        return redirect('home')  # ❌ block access

    student = Student.objects.get(id=id)

    if request.method == "POST":
        username = request.POST['username']
        dept_id = request.POST['department']

        student.user.username = username
        student.user.save()

        student.department = Department.objects.get(id=dept_id)
        student.save()

        return redirect('students')

    departments = Department.objects.all()
    return render(request, 'edit_student.html', {
        'student': student,
        'departments': departments
    })

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Staff, Department, Notice

@login_required
def admin_staff(request):

    if request.user.role != 'admin':
        return HttpResponse("Access Denied")

    staff_list = Staff.objects.filter(user__is_approved=True)

    # search
    search = request.GET.get('search')

    if search:
        staff_list = Staff.objects.filter(
            user__username__icontains=search
        )

    # 🔥 monitor exists check
    monitor_departments = []

    monitors = Staff.objects.filter(is_monitor=True)

    for m in monitors:
        monitor_departments.append(m.department.id)

    return render(request, 'admin_staff.html', {
        'staff': staff_list,
        'monitor_departments': monitor_departments
    })

    
@login_required
def add_notice(request):

    if request.user.role != 'admin':
        return HttpResponse("Access Denied")

    if request.method == "POST":

        title = request.POST.get("title")

        content = request.POST.get("content")

        Notice.objects.create(
            title=title,
            content=content,
            notice_type='admin',
            created_by=request.user
        )

        return redirect('admin_notices')

    notices = Notice.objects.all().order_by('-id')

    return render(
        request,
        'admin_notices.html',
        {
            'notices': notices
        }
    )

from django.shortcuts import render, redirect, get_object_or_404
from .models import Department

@login_required
def admin_departments(request):
    if not request.user.is_superuser:
        return redirect('login')

    if request.method == "POST":
        name = request.POST['name']
        Department.objects.create(name=name)
        return redirect('admin_departments')

    departments = Department.objects.all()
    return render(request, 'admin_departments.html', {'departments': departments})

def delete_department(request, id):
    dept = get_object_or_404(Department, id=id)
    dept.delete()
    return redirect('admin_departments')


def edit_department(request, id):
    dept = get_object_or_404(Department, id=id)

    if request.method == "POST":
        dept.name = request.POST['name']
        dept.save()
        return redirect('admin_departments')

    return render(request, 'edit_department.html', {'dept': dept})

from .models import Staff



def delete_staff(request, id):
    s = get_object_or_404(Staff, id=id)
    s.user.delete()   # delete user + staff
    return redirect('admin_staff')


def edit_staff(request, id):
    s = get_object_or_404(Staff, id=id)
    departments = Department.objects.all()

    if request.method == "POST":
        s.user.username = request.POST['username']
        s.department_id = request.POST['department']
        s.user.save()
        s.save()
        return redirect('admin_staff')

    return render(request, 'edit_staff.html', {
        'staff': s,
        'departments': departments
    })
from django.shortcuts import render, redirect, get_object_or_404
from .models import User

# 🔹 Show pending users


@login_required
def add_notice(request):

    if request.method == "POST":

        title = request.POST.get("title")
        content = request.POST.get("content")

        Notice.objects.create(
            title=title,
            content=content,
            created_by=request.user
        )

        return redirect('admin_notices')

    return render(request, 'add_notice.html')


@login_required
def student_dashboard(request):
    if not request.user.is_approved:
        return HttpResponse("Waiting for Staff Approval")
    
    return render(request, 'student_dashboard.html')


from django.db.models import Q

@login_required
def student_notices(request):

    student = Student.objects.get(user=request.user)

    notices = Notice.objects.filter(

        Q(notice_type='admin') |

        Q(
            notice_type='staff',
            department=student.department
        )

    ).order_by('-id')

    return render(
        request,
        'student_notices.html',
        {
            'notices': notices
        }
    )


@login_required
def staff_notices(request):

    staff = Staff.objects.get(user=request.user)

    notices = Notice.objects.filter(

        Q(notice_type='admin') |

        Q(
            notice_type='staff',
            department=staff.department
        )

    ).order_by('-id')

    return render(
        request,
        'staff_notices.html',
        {
            'notices': notices
        }
    )


@login_required
def student_profile(request):
    student = Student.objects.get(user=request.user)
    return render(request, 'student_profile.html', {'student': student})


from datetime import date
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from .models import Staff, Student, Attendance


@login_required
def staff_attendance(request):

    if request.user.role != 'staff':
        return HttpResponse("Access Denied")

    staff = Staff.objects.get(user=request.user)

    students = Student.objects.filter(
        department=staff.department,
        user__is_approved=True
    )

    if request.method == "POST":

        student_id = request.POST.get("student")

        attendance_date = request.POST.get("date")

        status = request.POST.get("status")

        student = Student.objects.get(id=student_id)

        Attendance.objects.create(
            student=student,
            date=attendance_date,
            status=status
        )

        return redirect('staff_attendance')

    return render(request,
                  'staff_attendance.html',
                  {
                      'students': students
                  })

from .models import Marks, Subject

@login_required
def admin_pending_staff(request):
    if request.user.role != 'admin':
        return HttpResponse("Access Denied")

    pending_staff = User.objects.filter(role='staff', is_approved=False)

    return render(request, 'admin_pending_staff.html', {
        'pending_staff': pending_staff
    })


from .models import Student, Subject, Marks

def staff_marks(request):

    staff = Staff.objects.get(user=request.user)

    students = Student.objects.filter(
        department=staff.department,
        user__is_approved=True
    )

    subjects = Subject.objects.filter(
        department=staff.department
    )

    if request.method == "POST":

        student_id = request.POST.get("student")
        subject_id = request.POST.get("subject")
        exam_type = request.POST.get("exam_type")
        marks_value = request.POST.get("marks")

        student = Student.objects.get(id=student_id)
        subject = Subject.objects.get(id=subject_id)

        Marks.objects.create(
            student=student,
            subject=subject,
            exam_type=exam_type,
            marks=marks_value
        )

    return render(request, "staff_marks.html", {
        "students": students,
        "subjects": subjects
    })

@login_required
def staff_profile(request):
    staff = Staff.objects.get(user=request.user)

    return render(request, 'staff_profile.html', {
        'staff': staff
    })

from datetime import date

@login_required
def student_attendance(request):
    if request.user.role != 'student':
        return HttpResponse("Access Denied")

    student = Student.objects.filter(user=request.user).first()

    if not student:
        return HttpResponse("Student not found")

    attendance = Attendance.objects.filter(student=student)

    return render(request, 'student_attendance.html', {
        'attendance': attendance
    })

def student_marks(request):

    student = Student.objects.get(user=request.user)

    marks = Marks.objects.filter(
        student=student
    )

    return render(request, "student_marks_view.html", {
        "marks": marks
    })


@login_required
def edit_student_profile(request):
    student = Student.objects.get(user=request.user)

    if request.method == "POST":
        student.phone = request.POST.get('phone')
        student.address = request.POST.get('address')
        student.save()

    return render(request, 'edit_student_profile.html', {'student': student})

from datetime import date

from .models import Department, Subject
from django.shortcuts import render, redirect, get_object_or_404


def manage_subjects(request, id):
    department = get_object_or_404(Department, id=id)
    subjects = Subject.objects.filter(department=department)

    if request.method == "POST":
        name = request.POST.get("name")

        if name:
            Subject.objects.create(
                name=name,
                department=department
            )
            return redirect('manage_subjects', id=id)

    return render(request, 'manage_subjects.html', {
        'department': department,
        'subjects': subjects
    })

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from .models import User, Staff, Student

@login_required
def staff_pending_students(request):

    staff = Staff.objects.filter(user=request.user).first()

    if not staff:
        return HttpResponse("Staff not found")

    # only monitor can access
    if not staff.is_monitor:
        return HttpResponse("Only class monitor can approve students")

    pending_students = Student.objects.filter(
        department=staff.department,
        user__is_approved=False
    )

    return render(request, 'staff_pending_students.html', {
        'pending_students': pending_students
    })

@login_required
def approve_staff(request, id):
    if request.user.role != 'admin':
        return HttpResponse("Access Denied")

    user = User.objects.get(id=id)
    user.is_approved = True
    user.save()

    return redirect('admin_pending_staff')

@login_required
def staff_approve_student(request, id):

    # get current staff
    staff = Staff.objects.filter(user=request.user).first()

    # only monitor can approve
    if not staff or not staff.is_monitor:
        return HttpResponse("Only class monitor can approve students")

    # get student
    student = Student.objects.filter(id=id).first()

    if not student:
        return HttpResponse("Student not found")

    # approve student user
    student.user.is_approved = True
    student.user.save()

    return redirect('staff_pending_students')


@login_required
def staff_delete_student(request, id):
    if request.user.role != 'staff':
        return HttpResponse("Access Denied")

    student = Student.objects.get(id=id)
    user = student.user

    student.delete()
    user.delete()

    return redirect('staff_pending_students')


@login_required
def delete_staff(request, id):

    staff = Staff.objects.filter(id=id).first()

    if not staff:
        return HttpResponse("Staff not found")

    user = staff.user

    # delete both
    staff.delete()
    user.delete()

    return redirect('admin_staff')


@login_required
def make_monitor(request, id):

    if request.user.role != 'admin':
        return HttpResponse("Access Denied")

    selected_staff = Staff.objects.get(id=id)

    # remove old monitor of same department
    Staff.objects.filter(
        department=selected_staff.department
    ).update(is_monitor=False)

    # make new monitor
    selected_staff.is_monitor = True
    selected_staff.save()

    return redirect('admin_staff')

@login_required
def remove_monitor(request, id):

    if request.user.role != 'admin':
        return HttpResponse("Access Denied")

    staff = Staff.objects.get(id=id)

    staff.is_monitor = False
    staff.save()

    return redirect('admin_staff')

@login_required
def delete_staff_user(request, id):

    user = User.objects.filter(id=id).first()

    if not user:
        return HttpResponse("User not found")

    user.delete()

    return redirect('admin_pending_staff')

@login_required
def staff_add_notice(request):

    if request.user.role != 'staff':
        return HttpResponse("Access Denied")

    staff = Staff.objects.get(user=request.user)

    if request.method == "POST":

        title = request.POST.get("title")

        content = request.POST.get("content")

        Notice.objects.create(
            title=title,
            content=content,
            notice_type='staff',
            department=staff.department,
            created_by=request.user
        )

        return redirect('staff_notices')

    return render(request, 'staff_add_notice.html')



@login_required
def admin_notices(request):

    notices = Notice.objects.all().order_by('-id')

    return render(
        request,
        'admin_notices.html',
        {
            'notices': notices
        }
    )