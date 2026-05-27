from django import forms
from django.contrib.auth.models import User, Group
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone
from .models import (
    Department, Course, AcademicSession, Staff, Student, 
    StaffAttendance, StudentAttendance, Assignment, AssignmentSubmission, 
    Timetable, Announcement, Notification, InternalMessage, 
    StaffTask, LeaveRequest, PersonalNote, ToDoItem, StudyPlan,
    Feedback, SystemSetting, StaffPerformance, StudentPerformance
)

# --- Base Form with styling ---
class BaseForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            if not isinstance(self.fields[field].widget, forms.CheckboxInput):
                self.fields[field].widget.attrs.update({'class': 'form-control'})

# --- Auth Forms ---

class StudentSignUpForm(UserCreationForm):
    name = forms.CharField(max_length=100)
    register_number = forms.CharField(max_length=20)
    email = forms.EmailField(label="Email Address")
    course_ref = forms.ModelChoiceField(queryset=Course.objects.all(), label="Course", required=False)
    year = forms.IntegerField(label="Current Year")
    section = forms.CharField(max_length=10, label="Section")

    class Meta:
        model = User
        fields = UserCreationForm.Meta.fields + ('email',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered.")
        if Student.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already associated with a student.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            student_group, _ = Group.objects.get_or_create(name='Student')
            user.groups.add(student_group)
            Student.objects.create(
                user=user,
                name=self.cleaned_data['name'],
                register_number=self.cleaned_data['register_number'],
                email=self.cleaned_data['email'],
                course_ref=self.cleaned_data['course_ref'],
                year=self.cleaned_data['year'],
                section=self.cleaned_data['section'],
                admission_date=timezone.now().date()
            )
        return user

class StaffSignUpForm(UserCreationForm):
    name = forms.CharField(max_length=100)
    email = forms.EmailField(label="Email Address")
    phone = forms.CharField(max_length=15, label="Phone Number")
    department_ref = forms.ModelChoiceField(queryset=Department.objects.all(), label="Department", required=False)
    role = forms.CharField(max_length=50, label="Designation/Role")

    class Meta:
        model = User
        fields = UserCreationForm.Meta.fields + ('email',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered.")
        if Staff.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already associated with a staff member.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            staff_group, _ = Group.objects.get_or_create(name='Staff')
            user.groups.add(staff_group)
            Staff.objects.create(
                user=user,
                name=self.cleaned_data['name'],
                email=self.cleaned_data['email'],
                phone=self.cleaned_data['phone'],
                department_ref=self.cleaned_data['department_ref'],
                role=self.cleaned_data['role'],
                date_of_joining=timezone.now().date(),
                salary=0.00
            )
        return user

# --- Core Management Forms ---

class DepartmentForm(BaseForm):
    class Meta:
        model = Department
        fields = '__all__'

class CourseForm(BaseForm):
    class Meta:
        model = Course
        fields = '__all__'

class AcademicSessionForm(BaseForm):
    class Meta:
        model = AcademicSession
        fields = '__all__'
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }

class StaffForm(BaseForm):
    class Meta:
        model = Staff
        fields = '__all__'
        exclude = ['user', 'last_login_ip']
        widgets = {'date_of_joining': forms.DateInput(attrs={'type': 'date'})}

class StudentForm(BaseForm):
    class Meta:
        model = Student
        fields = '__all__'
        exclude = ['user']
        widgets = {'admission_date': forms.DateInput(attrs={'type': 'date'})}

class StaffAttendanceForm(BaseForm):
    class Meta:
        model = StaffAttendance
        fields = '__all__'
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'check_in': forms.TimeInput(attrs={'type': 'time'}),
            'check_out': forms.TimeInput(attrs={'type': 'time'}),
        }

class StudentAttendanceForm(BaseForm):
    class Meta:
        model = StudentAttendance
        fields = '__all__'
        widgets = {'date': forms.DateInput(attrs={'type': 'date'})}

# --- Academic Forms ---

class AssignmentForm(BaseForm):
    class Meta:
        model = Assignment
        fields = ['title', 'description', 'course', 'file', 'due_date']
        widgets = {'due_date': forms.DateTimeInput(attrs={'type': 'datetime-local'})}

class AssignmentSubmissionForm(forms.ModelForm):
    class Meta:
        model = AssignmentSubmission
        fields = ['file']
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['file'].widget.attrs.update({'class': 'form-control'})

class GradeSubmissionForm(BaseForm):
    class Meta:
        model = AssignmentSubmission
        fields = ['marks_obtained', 'remarks']

class TimetableForm(BaseForm):
    class Meta:
        model = Timetable
        fields = '__all__'
        widgets = {
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }

class StaffPerformanceForm(BaseForm):
    class Meta:
        model = StaffPerformance
        fields = '__all__'
        widgets = {'month': forms.DateInput(attrs={'type': 'date'})}

class StudentPerformanceForm(BaseForm):
    class Meta:
        model = StudentPerformance
        fields = '__all__'

class StaffTaskForm(BaseForm):
    class Meta:
        model = StaffTask
        fields = '__all__'
        widgets = {'due_date': forms.DateInput(attrs={'type': 'date'})}

# --- Communication & Personal ---

class AnnouncementForm(BaseForm):
    class Meta:
        model = Announcement
        fields = '__all__'

class InternalMessageForm(BaseForm):
    class Meta:
        model = InternalMessage
        fields = ['recipient', 'subject', 'body']

class LeaveRequestForm(BaseForm):
    class Meta:
        model = LeaveRequest
        fields = ['from_date', 'to_date', 'reason']
        widgets = {
            'from_date': forms.DateInput(attrs={'type': 'date'}),
            'to_date': forms.DateInput(attrs={'type': 'date'}),
        }

class PersonalNoteForm(BaseForm):
    class Meta:
        model = PersonalNote
        fields = '__all__'
        exclude = ['user']

class ToDoItemForm(BaseForm):
    class Meta:
        model = ToDoItem
        fields = '__all__'
        exclude = ['student', 'created_at']
        widgets = {'due_date': forms.DateInput(attrs={'type': 'date'})}

class StudyPlanForm(BaseForm):
    class Meta:
        model = StudyPlan
        fields = '__all__'
        exclude = ['student']
        widgets = {'study_date': forms.DateInput(attrs={'type': 'date'})}

class FeedbackForm(BaseForm):
    class Meta:
        model = Feedback
        fields = ['content', 'is_anonymous']
