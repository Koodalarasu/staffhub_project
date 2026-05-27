from django.contrib import admin
from .models import (
    Department, Course, AcademicSession, Staff, Student, 
    StaffAttendance, StudentAttendance, Assignment, AssignmentSubmission, 
    Timetable, Announcement, Notification, InternalMessage, 
    StaffTask, LeaveRequest, PersonalNote, ToDoItem, StudyPlan, 
    AuditLog, Feedback, SystemSetting, StaffPerformance, StudentPerformance
)

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'department')

@admin.register(AcademicSession)
class AcademicSessionAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'start_date', 'end_date')

@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'role', 'department_ref', 'status')
    search_fields = ('name', 'email')
    list_filter = ('role', 'department_ref', 'status')

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('register_number', 'name', 'course_ref', 'year', 'status')
    search_fields = ('name', 'register_number')
    list_filter = ('course_ref', 'year', 'status')

@admin.register(StaffAttendance)
class StaffAttendanceAdmin(admin.ModelAdmin):
    list_display = ('staff', 'date', 'status', 'check_in', 'check_out')
    list_filter = ('date', 'status')

@admin.register(StudentAttendance)
class StudentAttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'date', 'status')
    list_filter = ('date', 'status')

admin.site.register(Assignment)
admin.site.register(AssignmentSubmission)
admin.site.register(Timetable)
admin.site.register(Announcement)
admin.site.register(Notification)
admin.site.register(InternalMessage)
admin.site.register(StaffTask)
admin.site.register(LeaveRequest)
admin.site.register(PersonalNote)
admin.site.register(ToDoItem)
admin.site.register(StudyPlan)
admin.site.register(AuditLog)
admin.site.register(Feedback)
admin.site.register(SystemSetting)
admin.site.register(StaffPerformance)
admin.site.register(StudentPerformance)
