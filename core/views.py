from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User, Group, Permission
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Count, Q
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from .forms_advanced import ProfileUpdateForm, StaffSelfReviewForm
from django.contrib.auth.forms import PasswordChangeForm
from .models import (
    Department, Course, AcademicSession, Staff, Student, 
    StaffAttendance, StudentAttendance, Assignment, AssignmentSubmission, 
    Timetable, Announcement, Notification, InternalMessage, 
    StaffTask, LeaveRequest, PersonalNote, ToDoItem, StudyPlan,
    Feedback, SystemSetting, StaffPerformance, StudentPerformance, AuditLog, StaffSelfReview
)
from .forms import (
    DepartmentForm, CourseForm, StaffForm, StudentForm, 
    StaffAttendanceForm, StudentAttendanceForm, AssignmentForm, AssignmentSubmissionForm,
    TimetableForm, AnnouncementForm, InternalMessageForm, LeaveRequestForm, 
    PersonalNoteForm, ToDoItemForm, StudyPlanForm, FeedbackForm,
    StudentSignUpForm, StaffSignUpForm, StaffPerformanceForm, StudentPerformanceForm, StaffTaskForm,
    AcademicSessionForm, GradeSubmissionForm
)
from .decorators import admin_required, staff_required, student_required
import csv
from datetime import datetime
import openpyxl
from io import BytesIO
from django.template.loader import get_template
from xhtml2pdf import pisa
from .forms_advanced import ProfileUpdateForm
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash

# --- Helpers ---
def log_action(user, action_type, details="", ip="127.0.0.1"):
    AuditLog.objects.create(performed_by=user, action_type=action_type, details=details, ip_address=ip)

def notify_user(user, title, message):
    Notification.objects.create(user=user, title=title, message=message)

# --- Authentication ---
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            log_action(user, "LOGIN", f"User logged in from {request.META.get('REMOTE_ADDR')}")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def student_signup(request):
    if request.method == 'POST':
        form = StudentSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = StudentSignUpForm()
    return render(request, 'auth/signup_student.html', {'form': form})

def staff_signup(request):
    if request.method == 'POST':
        form = StaffSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = StaffSignUpForm()
    return render(request, 'auth/signup_staff.html', {'form': form})

def logout_view(request):
    log_action(request.user, "LOGOUT")
    logout(request)
    return redirect('login')

# --- Dashboards ---
@login_required
def dashboard(request):
    user = request.user
    announcements = Announcement.objects.all().order_by('-created_at')[:5]
    if not user.is_superuser:
        if hasattr(user, 'staff'):
            announcements = Announcement.objects.filter(target_role__in=['All', 'Staff']).order_by('-created_at')[:5]
        elif hasattr(user, 'student'):
            announcements = Announcement.objects.filter(target_role__in=['All', 'Student']).order_by('-created_at')[:5]

    notifications = user.notifications.filter(is_read=False)[:5] if hasattr(user, 'notifications') else user.notification_set.filter(is_read=False)[:5]

    # Explicit Welcome Message Logic
    if not request.session.get('welcome_shown'):
        if user.is_superuser:
            messages.info(request, "Welcome! You have entered the ADMIN SECTION.")
        elif hasattr(user, 'staff'):
            messages.info(request, "Welcome! You have entered the STAFF SECTION.")
        elif hasattr(user, 'student'):
            messages.info(request, "Welcome! You have entered the STUDENT SECTION.")
        request.session['welcome_shown'] = True

    if user.is_superuser:
        context = {
            'total_staff': Staff.objects.count(),
            'total_students': Student.objects.count(),
            'pending_leaves': LeaveRequest.objects.filter(status='Pending').count(),
            'dept_counts': Staff.objects.values('department_ref__name').annotate(count=Count('id')),
            'student_course_counts': Student.objects.values('course_ref__name').annotate(count=Count('id')),
            'announcements': announcements,
            'notifications': notifications,
        }
        return render(request, 'dashboard.html', context)
    
    if hasattr(user, 'staff'):
        context = {
            'staff': user.staff,
            'my_tasks': StaffTask.objects.filter(staff=user.staff, status='Pending'),
            'announcements': announcements,
            'notifications': notifications,
        }
        return render(request, 'dashboard_staff.html', context)

    if hasattr(user, 'student'):
        student = user.student
        my_todos = ToDoItem.objects.filter(student=student).order_by('is_completed', 'due_date')
        
        # Calculate dynamic stats
        total_attendance_days = StudentAttendance.objects.filter(student=student).count()
        present_days = StudentAttendance.objects.filter(student=student, status='Present').count()
        attendance_pct = (present_days / total_attendance_days * 100) if total_attendance_days > 0 else 0
        
        pending_assignments = Assignment.objects.filter(course=student.course_ref).exclude(
            assignmentsubmission__student=student
        ).count()
        
        unread_messages = InternalMessage.objects.filter(recipient=user, is_read=False).count()
        
        context = {
            'student': student,
            'my_todos': my_todos,
            'announcements': announcements,
            'notifications': notifications,
            'attendance_pct': round(attendance_pct, 1),
            'pending_assignments_count': pending_assignments,
            'unread_messages_count': unread_messages,
        }
        return render(request, 'dashboard_student.html', context)

    return render(request, 'dashboard.html', {'announcements': announcements})

# --- Admin Modules ---

@admin_required
def dep_list(request):
    deps = Department.objects.all()
    if request.method == 'POST':
        form = DepartmentForm(request.POST) # Quick add
        if form.is_valid(): form.save(); messages.success(request, "Department added."); return redirect('dep_list')
    return render(request, 'admin_tools/dep_list.html', {'deps': deps, 'form': DepartmentForm()})

@admin_required
def dep_delete(request, pk):
    dep = get_object_or_404(Department, pk=pk)
    dep.delete()
    messages.success(request, "Department deleted.")
    return redirect('dep_list')

@admin_required
def course_list(request):
    courses = Course.objects.all()
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid(): form.save(); messages.success(request, "Course registered."); return redirect('course_list')
    return render(request, 'admin_tools/course_list.html', {'courses': courses, 'form': CourseForm()})

@admin_required
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    course.delete()
    messages.success(request, "Course deleted.")
    return redirect('course_list')

@admin_required
def staff_list(request):
    staff = Staff.objects.all()
    q = request.GET.get('q', '')
    if q:
        staff = staff.filter(
            Q(name__icontains=q) | Q(email__icontains=q)
        )
    return render(request, 'staff/staff_list.html', {'staff_members': staff})

@admin_required
def staff_add(request):
    if request.method == 'POST':
        form = StaffForm(request.POST)
        if form.is_valid(): form.save(); messages.success(request, "Staff record created."); return redirect('staff_list')
    return render(request, 'staff/staff_form.html', {'form': StaffForm(), 'title': 'Create Staff Record'})

@admin_required
def staff_edit(request, pk):
    staff = get_object_or_404(Staff, pk=pk)
    if request.method == 'POST':
        form = StaffForm(request.POST, instance=staff)
        if form.is_valid(): form.save(); messages.success(request, "Staff record updated."); return redirect('staff_list')
    return render(request, 'staff/staff_form.html', {'form': StaffForm(instance=staff), 'title': 'Edit Staff Record'})

@admin_required
def staff_delete(request, pk):
    staff = get_object_or_404(Staff, pk=pk)
    if request.method == 'POST':
        staff.delete(); messages.success(request, "Staff record removed."); return redirect('staff_list')
    return render(request, 'staff/staff_confirm_delete.html', {'object': staff, 'staff': staff})

@admin_required
def student_list(request):
    students = Student.objects.all()
    q = request.GET.get('q', '')
    if q:
        students = students.filter(
            Q(name__icontains=q) | Q(register_number__icontains=q)
        )
    return render(request, 'student/student_list.html', {'students': students})

@admin_required
def student_add(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid(): form.save(); messages.success(request, "Student record created."); return redirect('student_list')
    return render(request, 'student/student_form.html', {'form': StudentForm(), 'title': 'Create Student Record'})

@admin_required
def student_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid(): form.save(); messages.success(request, "Student record updated."); return redirect('student_list')
    return render(request, 'student/student_form.html', {'form': StudentForm(instance=student), 'title': 'Edit Student Record'})

@admin_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.delete(); messages.success(request, "Student record removed."); return redirect('student_list')
    return render(request, 'student/student_confirm_delete.html', {'object': student, 'student': student})

@admin_required
def audit_log_list(request):
    logs = AuditLog.objects.all().order_by('-timestamp')
    return render(request, 'features/audit_logs.html', {'logs': logs})

# --- Staff Modules ---


@login_required
def attendance_dashboard(request):
    user = request.user
    is_admin = user.is_superuser
    is_staff_role = hasattr(user, 'staff')
    
    my_attendance = []
    present_days = 0
    leave_days = 0
    absent_days = 0
    total_days = 0
    pct = 0
    
    if is_staff_role:
        all_att = StaffAttendance.objects.filter(staff=user.staff)
        my_attendance = all_att.order_by('-date')[:20]
    elif hasattr(user, 'student'):
        all_att = StudentAttendance.objects.filter(student=user.student)
        my_attendance = all_att.order_by('-date')[:20]
    else:
        all_att = []

    if all_att:
        total_days = all_att.count()
        present_days = all_att.filter(status='Present').count()
        leave_days = all_att.filter(status='Leave').count()
        absent_days = all_att.filter(status='Absent').count()
        if total_days > 0:
            pct = round((present_days / total_days) * 100, 1)
        
    context = {
        'is_admin': is_admin,
        'is_staff_role': is_staff_role,
        'my_attendance': my_attendance,
        'present_days': present_days,
        'leave_days': leave_days,
        'absent_days': absent_days,
        'attendance_pct': pct,
    }
    return render(request, 'academic/attendance.html', context)

@staff_required
def mark_attendance(request):
    if request.method == 'POST':
        form = StudentAttendanceForm(request.POST)
        if form.is_valid(): 
            form.save()
            messages.success(request, "Attendance record saved.")
            return redirect('attendance_dashboard')
    else:
        form = StudentAttendanceForm()
    return render(request, 'academic/mark_student_attendance.html', {'form': form, 'title': 'Mark Student Attendance'})

@staff_required
def assignment_manage(request):
    assignments = Assignment.objects.filter(created_by=request.user.staff)
    if request.method == 'POST':
        form = AssignmentForm(request.POST, request.FILES)
        if form.is_valid():
            a = form.save(commit=False)
            a.created_by = request.user.staff
            a.save()
            messages.success(request, "Assignment created.")
            return redirect('assignment_manage')
    return render(request, 'academic/assignment_list.html', {'assignments': assignments, 'form': AssignmentForm()})

@staff_required
def assignment_delete(request, pk):
    a = get_object_or_404(Assignment, pk=pk, created_by=request.user.staff)
    a.delete()
    messages.success(request, "Assignment deleted.")
    return redirect('assignment_manage')

# --- Personal & Feature Tools ---

@login_required
def note_list(request):
    notes = PersonalNote.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'features/notes.html', {'notes': notes})

@login_required
def personal_note_create(request):
    if request.method == 'POST':
        form = PersonalNoteForm(request.POST)
        if form.is_valid():
            n = form.save(commit=False)
            n.user = request.user
            n.save()
            messages.success(request, "Note created.")
            return redirect('note_list')
    return render(request, 'features/note_form.html', {'form': PersonalNoteForm(), 'title': 'Create Note'})

@login_required
def personal_note_edit(request, pk):
    note = get_object_or_404(PersonalNote, pk=pk, user=request.user)
    if request.method == 'POST':
        form = PersonalNoteForm(request.POST, instance=note)
        if form.is_valid(): form.save(); messages.success(request, "Note updated."); return redirect('note_list')
    return render(request, 'features/note_form.html', {'form': PersonalNoteForm(instance=note), 'title': 'Edit Note'})

@login_required
def personal_note_delete(request, pk):
    note = get_object_or_404(PersonalNote, pk=pk, user=request.user)
    note.delete()
    messages.success(request, "Note deleted.")
    return redirect('note_list')

@staff_required
def staff_tasks(request):
    tasks = StaffTask.objects.filter(staff=request.user.staff).order_by('status', 'due_date')
    return render(request, 'features/staff_tasks.html', {'tasks': tasks})

@staff_required
def update_task_status(request, pk):
    task = get_object_or_404(StaffTask, pk=pk, staff=request.user.staff)
    task.status = 'Completed' if task.status == 'Pending' else 'Pending'
    task.save()
    messages.success(request, "Task status updated.")
    return redirect('staff_tasks')

# --- Student Modules ---

@student_required
def student_assignments(request):
    assignments = Assignment.objects.filter(course=request.user.student.course_ref)
    submissions = AssignmentSubmission.objects.filter(student=request.user.student)
    return render(request, 'academic/student_assignments.html', {'assignments': assignments, 'submissions': submissions})

@student_required
def submit_assignment(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    if request.method == 'POST':
        form = AssignmentSubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            s = form.save(commit=False)
            s.assignment = assignment
            s.student = request.user.student
            s.save()
            messages.success(request, "Assignment submitted successfully.")
            return redirect('student_assignments')
    return render(request, 'academic/assignment_submit.html', {'form': AssignmentSubmissionForm(), 'assignment': assignment})

# --- Common Features ---

@login_required
def profile_view(request):
    user = request.user
    if request.method == 'POST':
        if 'update_profile' in request.POST:
            p_form = ProfileUpdateForm(request.POST, instance=user)
            if p_form.is_valid():
                p_form.save()
                messages.success(request, "Profile updated successfully.")
                return redirect('profile_view')
        elif 'change_password' in request.POST:
            pwd_form = PasswordChangeForm(user, request.POST)
            if pwd_form.is_valid():
                user = pwd_form.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Password changed successfully.")
                return redirect('profile_view')
            else:
                messages.error(request, "Error changing password. Please check the requirements.")
    
    p_form = ProfileUpdateForm(instance=user)
    pwd_form = PasswordChangeForm(user)
    
    return render(request, 'profile.html', {
        'p_form': p_form, 
        'pwd_form': pwd_form
    })

@login_required
def message_center(request):
    msgs = InternalMessage.objects.filter(recipient=request.user).order_by('-created_at')
    if request.method == 'POST':
        form = InternalMessageForm(request.POST)
        if form.is_valid():
            m = form.save(commit=False)
            m.sender = request.user
            m.save()
            messages.success(request, "Message sent.")
            return redirect('message_center')
    return render(request, 'communication/messages.html', {'msgs': msgs, 'form': InternalMessageForm()})

@login_required
def leave_center(request):
    leaves = LeaveRequest.objects.filter(user=request.user) if not request.user.is_superuser else LeaveRequest.objects.all()
    if request.method == 'POST':
        form = LeaveRequestForm(request.POST)
        if form.is_valid():
            l = form.save(commit=False)
            l.user = request.user
            l.save()
            messages.success(request, "Leave request submitted.")
            return redirect('leave_center')
    return render(request, 'features/leaves.html', {'leaves': leaves, 'form': LeaveRequestForm()})

@admin_required
def approve_leave(request, pk):
    l = get_object_or_404(LeaveRequest, pk=pk)
    l.status = 'Approved'
    l.save()
    notify_user(l.user, "Leave Approved", f"Your leave request from {l.from_date} has been approved.")
    return redirect('leave_center')

@admin_required
def reject_leave(request, pk):
    l = get_object_or_404(LeaveRequest, pk=pk)
    l.status = 'Rejected'
    l.save()
    notify_user(l.user, "Leave Rejected", f"Your leave request from {l.from_date} has been rejected.")
    return redirect('leave_center')

# --- Performance & Records ---

@login_required
def performance_list(request):
    user = request.user
    context = {
        'is_admin': user.is_superuser,
        'is_staff': hasattr(user, 'staff'),
        'is_student': hasattr(user, 'student'),
    }
    
    if user.is_superuser:
        context['staff_perf'] = StaffPerformance.objects.all().order_by('-month')
        context['student_perf'] = StudentPerformance.objects.all()
    elif hasattr(user, 'staff'):
        context['my_perf'] = StaffPerformance.objects.filter(staff=user.staff).order_by('-month')
    elif hasattr(user, 'student'):
        context['my_perf'] = StudentPerformance.objects.filter(student=user.student)
        
    return render(request, 'academic/performance_list.html', context)

@admin_required
def performance_add_staff(request):
    if request.method == 'POST':
        form = StaffPerformanceForm(request.POST)
        if form.is_valid(): form.save(); messages.success(request, "Staff performance record added."); return redirect('performance_list')
    return render(request, 'academic/performance_form.html', {'form': StaffPerformanceForm(), 'title': 'Add Staff Performance'})

@staff_required
def performance_add_student(request):
    if request.method == 'POST':
        form = StudentPerformanceForm(request.POST)
        if form.is_valid(): form.save(); messages.success(request, "Student performance record added."); return redirect('performance_list')
    return render(request, 'academic/performance_form.html', {'form': StudentPerformanceForm(), 'title': 'Add Student Performance'})

# --- Study Planner ---

@student_required
def study_planner(request):
    plans = StudyPlan.objects.filter(student=request.user.student).order_by('study_date')
    return render(request, 'features/study_planner.html', {'plans': plans})

@student_required
def study_plan_create(request):
    if request.method == 'POST':
        form = StudyPlanForm(request.POST)
        if form.is_valid():
            s = form.save(commit=False)
            s.student = request.user.student
            s.save()
            return redirect('study_planner')
    return render(request, 'features/study_plan_form.html', {'form': StudyPlanForm()})

@student_required
def study_plan_delete(request, pk):
    s = get_object_or_404(StudyPlan, pk=pk, student=request.user.student)
    s.delete()
    return redirect('study_planner')

# --- To-Do Items ---

@student_required
def todo_add(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        due_date = request.POST.get('due_date')
        description = request.POST.get('description', '')
        priority = request.POST.get('priority', 'Medium')
        if title and due_date:
            ToDoItem.objects.create(
                student=request.user.student, 
                title=title, 
                due_date=due_date,
                description=description,
                priority=priority
            )
            messages.success(request, "Task added successfully!")
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))

@student_required
def todo_toggle(request, pk):
    t = get_object_or_404(ToDoItem, pk=pk, student=request.user.student)
    t.is_completed = not t.is_completed
    t.save()
    return redirect('dashboard')

@student_required
def todo_delete(request, pk):
    t = get_object_or_404(ToDoItem, pk=pk, student=request.user.student)
    t.delete()
    messages.success(request, "Task deleted successfully!")
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))

@student_required
def task_manager(request):
    student = request.user.student
    my_todos = ToDoItem.objects.filter(student=student).order_by('is_completed', 'due_date')
    
    total_tasks = my_todos.count()
    pending_tasks = my_todos.filter(is_completed=False).count()
    completed_tasks = my_todos.filter(is_completed=True).count()
    
    context = {
        'my_todos': my_todos,
        'total_tasks': total_tasks,
        'pending_tasks': pending_tasks,
        'completed_tasks': completed_tasks,
    }
    return render(request, 'features/task_manager.html', context)

@login_required
def search_view(request):
    q = request.GET.get('q', '')
    staff = Staff.objects.filter(name__icontains=q) if q else []
    students = Student.objects.filter(name__icontains=q) if q else []
    return render(request, 'search_results.html', {'staff': staff, 'students': students, 'q': q})

@login_required
def search_api(request):
    q = request.GET.get('q', '')
    results = []
    if q:
        staff = Staff.objects.filter(name__icontains=q)[:5]
        students = Student.objects.filter(name__icontains=q)[:5]
        for s in staff: results.append({'name': s.name, 'type': 'Staff'})
        for st in students: results.append({'name': st.name, 'type': 'Student'})
    return JsonResponse({'results': results})

@admin_required
def export_attendance_pdf(request):
    start_date = request.GET.get('start')
    if not start_date: 
        messages.error(request, "Please select a date for the report.")
        return redirect('report_center')
    
    staff_att = StaffAttendance.objects.filter(date=start_date)
    student_att = StudentAttendance.objects.filter(date=start_date)
    
    context = {
        'start_date': start_date,
        'end_date': start_date,
        'staff_attendance': staff_att,
        'student_attendance': student_att,
        'today': datetime.now().date(),
    }
    
    template = get_template('features/attendance_report_pdf.html')
    html = template.render(context)
    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(html.encode("UTF-8")), result)
    
    if not pdf.err:
        return HttpResponse(result.getvalue(), content_type='application/pdf')
    return HttpResponse("Error generating PDF", status=400)

@admin_required
def report_center(request):
    return render(request, 'features/reports.html')

@admin_required
def export_staff_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="staff.csv"'
    writer = csv.writer(response)
    writer.writerow(['Name', 'Email', 'Role'])
    for s in Staff.objects.all(): writer.writerow([s.name, s.email, s.role])
    return response

# --- Notification Logic ---
@login_required
def mark_read(request, pk):
    n = get_object_or_404(Notification, pk=pk, user=request.user)
    n.is_read = True
    n.save()
    return JsonResponse({'status': 'ok'})


@login_required
def announcement_list(request):
    announcements = Announcement.objects.all().order_by('-created_at')
    return render(request, 'features/announcements.html', {'announcements': announcements})

@admin_required
def announcement_create(request):
    if request.method == 'POST':
        form = AnnouncementForm(request.POST)
        if form.is_valid(): form.save(); messages.success(request, "Announcement published."); return redirect('announcement_list')
    return render(request, 'features/announcement_form.html', {'form': AnnouncementForm(), 'title': 'Create Announcement'})

@admin_required
def announcement_edit(request, pk):
    ann = get_object_or_404(Announcement, pk=pk)
    if request.method == 'POST':
        form = AnnouncementForm(request.POST, instance=ann)
        if form.is_valid(): form.save(); messages.success(request, "Announcement updated."); return redirect('announcement_list')
    return render(request, 'features/announcement_form.html', {'form': AnnouncementForm(instance=ann), 'title': 'Edit Announcement'})

@admin_required
def announcement_delete(request, pk):
    ann = get_object_or_404(Announcement, pk=pk)
    ann.delete()
    messages.success(request, "Announcement deleted.")
    return redirect('announcement_list')

# --- New Added Features ---

@admin_required
def session_list(request):
    sessions = AcademicSession.objects.all().order_by('-start_date')
    if request.method == 'POST':
        form = AcademicSessionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Academic session added.")
            return redirect('session_list')
    return render(request, 'admin_tools/session_list.html', {'sessions': sessions, 'form': AcademicSessionForm()})

@admin_required
def session_delete(request, pk):
    s = get_object_or_404(AcademicSession, pk=pk)
    s.delete()
    messages.success(request, "Session deleted.")
    return redirect('session_list')

@staff_required
def assignment_submissions(request, assignment_pk):
    assignment = get_object_or_404(Assignment, pk=assignment_pk, created_by=request.user.staff)
    submissions = AssignmentSubmission.objects.filter(assignment=assignment)
    return render(request, 'academic/assignment_submissions.html', {'assignment': assignment, 'submissions': submissions})

@staff_required
def grade_submission(request, pk):
    submission = get_object_or_404(AssignmentSubmission, pk=pk, assignment__created_by=request.user.staff)
    if request.method == 'POST':
        form = GradeSubmissionForm(request.POST, instance=submission)
        if form.is_valid():
            form.save()
            messages.success(request, "Submission graded.")
            return redirect('assignment_submissions', assignment_pk=submission.assignment.pk)
    else:
        form = GradeSubmissionForm(instance=submission)
    return render(request, 'academic/grade_form.html', {'form': form, 'submission': submission})

@login_required
def timetable_view(request):
    user = request.user
    if user.is_superuser:
        timetable = Timetable.objects.all().order_by('day', 'start_time')
    elif hasattr(user, 'staff'):
        timetable = Timetable.objects.filter(staff=user.staff).order_by('day', 'start_time')
    elif hasattr(user, 'student'):
        timetable = Timetable.objects.filter(course=user.student.course_ref).order_by('day', 'start_time')
    else:
        timetable = []
    
    return render(request, 'academic/timetable.html', {'timetable': timetable})

@admin_required
def timetable_manage(request):
    timetable = Timetable.objects.all().order_by('day', 'start_time')
    if request.method == 'POST':
        form = TimetableForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Timetable entry added.")
            return redirect('timetable_manage')
    return render(request, 'academic/timetable_manage.html', {'timetable': timetable, 'form': TimetableForm()})

@admin_required
def timetable_delete(request, pk):
    t = get_object_or_404(Timetable, pk=pk)
    t.delete()
    messages.success(request, "Timetable entry deleted.")
    return redirect('timetable_manage')

@login_required
def submit_feedback(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            f = form.save(commit=False)
            f.user = request.user
            f.save()
            messages.success(request, "Thank you for your feedback!")
            return redirect('dashboard')
    return render(request, 'communication/feedback_form.html', {'form': FeedbackForm()})

@admin_required
def feedback_list(request):
    feedbacks = Feedback.objects.all().order_by('-created_at')
    return render(request, 'communication/feedback_list.html', {'feedbacks': feedbacks})

@admin_required
def system_settings(request):
    settings = SystemSetting.objects.all()
    if request.method == 'POST':
        if 'backup_db' in request.POST:
            log_action(request.user, "BACKUP", "System database backup initiated.")
            messages.success(request, "Database backup created successfully (simulated).")
            return redirect('system_settings')
            
        key = request.POST.get('key')
        value = request.POST.get('value')
        desc = request.POST.get('description')
        
        if key and value:
            obj, created = SystemSetting.objects.get_or_create(key=key)
            obj.value = value
            obj.description = desc
            obj.save()
            messages.success(request, f"Setting '{key}' saved.")
            log_action(request.user, "SETTINGS_UPDATE", f"Updated setting {key}")
            return redirect('system_settings')
            
@login_required
def calendar_view(request):
    assignments = []
    if hasattr(request.user, 'student'):
        assignments = Assignment.objects.filter(course=request.user.student.course_ref)
    
    context = {
        'today': datetime.now(),
        'assignments': assignments
    }
    return render(request, 'features/calendar.html', context)

@staff_required
def staff_self_review(request):
    reviews = StaffSelfReview.objects.filter(staff=request.user.staff).order_by('-submission_date')
    if request.method == 'POST':
        form = StaffSelfReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.staff = request.user.staff
            review.save()
            messages.success(request, "Self-review submitted successfully.")
            return redirect('staff_self_review')
    else:
        # Auto-fill period
        current_period = datetime.now().strftime("%B %Y")
        form = StaffSelfReviewForm(initial={'period': current_period})
        
    return render(request, 'staff/self_review.html', {'form': form, 'reviews': reviews})
