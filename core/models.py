from django.db import models
from django.contrib.auth.models import AbstractUser


# 🔐 Custom User
class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('staff', 'Staff'),
        ('student', 'Student'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    is_approved = models.BooleanField(default=False)

    def __str__(self):
        return self.username


# 🏢 Department
class Department(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# 👨‍🎓 Student
class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE
    )

    roll_no = models.CharField(
        max_length=20,
        unique=True
    )

    # ✅ approval system
    approved = models.BooleanField(default=False)

    age = models.IntegerField(
        null=True,
        blank=True
    )

    phone = models.CharField(
        max_length=15,
        null=True,
        blank=True
    )

    email = models.EmailField(
        null=True,
        blank=True
    )

    father_name = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    mother_name = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    address = models.TextField(
        null=True,
        blank=True
    )

    def __str__(self):
        return self.user.username


# 👨‍🏫 Staff
class Staff(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)

    # Profile Details
    phone = models.CharField(max_length=15, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    degree = models.CharField(max_length=100, null=True, blank=True)
    experience = models.IntegerField(null=True, blank=True)
    address = models.TextField(null=True, blank=True)

    # Class Monitor
    is_monitor = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username


# 📚 Subject
class Subject(models.Model):
    name = models.CharField(max_length=100)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.name} ({self.department.name})"


# 📢 Notice (IMPORTANT - RESTORED)
class Notice(models.Model):

    NOTICE_TYPES = (
        ('Admin', 'Admin'),
        ('Staff', 'Staff'),
    )

    title = models.CharField(max_length=200)

    content = models.TextField()

    notice_type = models.CharField(
    max_length=20,
    choices=NOTICE_TYPES,
    null=True,
    blank=True
)

    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.title

# 📊 Attendance
class Attendance(models.Model):

    STATUS_CHOICES = (
        ('Present', 'Present'),
        ('Absent', 'Absent'),
    )

    MONTH_CHOICES = (
        ('January', 'January'),
        ('February', 'February'),
        ('March', 'March'),
        ('April', 'April'),
        ('May', 'May'),
        ('June', 'June'),
        ('July', 'July'),
        ('August', 'August'),
        ('September', 'September'),
        ('October', 'October'),
        ('November', 'November'),
        ('December', 'December'),
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE
    )

    month = models.CharField(
        max_length=20,
        choices=MONTH_CHOICES,
        null=True,
        blank=True
    )

    date = models.DateField()
    

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES
    )

    def __str__(self):
        return f"{self.student.user.username} - {self.month}"

# 📈 Marks
class Marks(models.Model):

    EXAM_TYPES = (
        ('Internal 1', 'Internal 1'),
        ('Internal 2', 'Internal 2'),
        ('Model Exam', 'Model Exam'),
        ('Board Exam', 'Board Exam'),
    )

    student = models.ForeignKey(Student, on_delete=models.CASCADE)

    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)

    exam_type = models.CharField(
    max_length=20,
    choices=EXAM_TYPES,
    null=True,
    blank=True
)

    marks = models.IntegerField()

    def __str__(self):
        return f"{self.student.user.username} - {self.exam_type}"
    
