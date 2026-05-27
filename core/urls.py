from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('', views.login_view, name='login'),
    path('signup/student/', views.student_signup, name='student_signup'),
    path('signup/staff/', views.staff_signup, name='staff_signup'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Admin Tools
    path('admin-tools/departments/', views.dep_list, name='dep_list'),
    path('admin-tools/departments/delete/<int:pk>/', views.dep_delete, name='dep_delete'),
    path('admin-tools/courses/', views.course_list, name='course_list'),
    path('admin-tools/courses/delete/<int:pk>/', views.course_delete, name='course_delete'),
    
    path('staff/', views.staff_list, name='staff_list'),
    path('staff/add/', views.staff_add, name='staff_add'),
    path('staff/edit/<int:pk>/', views.staff_edit, name='staff_edit'),
    path('staff/delete/<int:pk>/', views.staff_delete, name='staff_delete'),
    
    path('students/', views.student_list, name='student_list'),
    path('students/add/', views.student_add, name='student_add'),
    path('students/edit/<int:pk>/', views.student_edit, name='student_edit'),
    path('students/delete/<int:pk>/', views.student_delete, name='student_delete'),
    
    path('audit-logs/', views.audit_log_list, name='audit_log_list'),
    
    # Staff Tools
    # Academic
    path('attendance/', views.attendance_dashboard, name='attendance_dashboard'),
    path('attendance/mark/', views.mark_attendance, name='mark_attendance'),
    path('assignments/manage/', views.assignment_manage, name='assignment_manage'),
    path('assignments/delete/<int:pk>/', views.assignment_delete, name='assignment_delete'),
    
    path('notes/', views.note_list, name='note_list'),
    path('notes/create/', views.personal_note_create, name='personal_note_create'),
    path('notes/edit/<int:pk>/', views.personal_note_edit, name='personal_note_edit'),
    path('notes/delete/<int:pk>/', views.personal_note_delete, name='personal_note_delete'),
    
    path('staff/tasks/', views.staff_tasks, name='staff_tasks'),
    path('staff/tasks/update/<int:pk>/', views.update_task_status, name='update_task_status'),
    path('assignments/student/', views.student_assignments, name='student_assignments'),
    path('assignments/student/', views.student_assignments, name='student_assignments'),
    path('assignments/submit/<int:pk>/', views.submit_assignment, name='submit_assignment'),
    path('staff/self-review/', views.staff_self_review, name='staff_self_review'),
    path('calendar/', views.calendar_view, name='calendar_view'),
    
    # Common Tools
    path('profile/', views.profile_view, name='profile_view'),
    path('messages/', views.message_center, name='message_center'),
    path('leaves/', views.leave_center, name='leave_center'),
    path('search/', views.search_view, name='search_view'),
    path('search/api/', views.search_api, name='search_api'),
    path('notifications/mark-read/<int:pk>/', views.mark_read, name='mark_read'),
    path('announcements/', views.announcement_list, name='announcement_list'),
    path('announcements/create/', views.announcement_create, name='announcement_create'),
    path('announcements/edit/<int:pk>/', views.announcement_edit, name='announcement_edit'),
    path('announcements/delete/<int:pk>/', views.announcement_delete, name='announcement_delete'),
    
    # Personal & Academic Tools
    path('performance/', views.performance_list, name='performance_list'),
    path('performance/add/staff/', views.performance_add_staff, name='performance_add_staff'),
    path('performance/add/student/', views.performance_add_student, name='performance_add_student'),
    
    path('study-planner/', views.study_planner, name='study_planner'),
    path('study-planner/add/', views.study_plan_create, name='study_plan_create'),
    path('study-planner/delete/<int:pk>/', views.study_plan_delete, name='study_plan_delete'),
    
    path('todo/add/', views.todo_add, name='todo_add'),
    path('todo/toggle/<int:pk>/', views.todo_toggle, name='todo_toggle'),
    path('todo/delete/<int:pk>/', views.todo_delete, name='todo_delete'),
    path('task-manager/', views.task_manager, name='task_manager'),
    
    path('leaves/approve/<int:pk>/', views.approve_leave, name='approve_leave'),
    path('leaves/reject/<int:pk>/', views.reject_leave, name='reject_leave'),
    
    # New Features
    path('admin-tools/sessions/', views.session_list, name='session_list'),
    path('admin-tools/sessions/delete/<int:pk>/', views.session_delete, name='session_delete'),
    
    path('assignments/submissions/<int:assignment_pk>/', views.assignment_submissions, name='assignment_submissions'),
    path('assignments/grade/<int:pk>/', views.grade_submission, name='grade_submission'),
    
    path('timetable/', views.timetable_view, name='timetable_view'),
    path('admin-tools/timetable/', views.timetable_manage, name='timetable_manage'),
    path('admin-tools/timetable/delete/<int:pk>/', views.timetable_delete, name='timetable_delete'),
    
    path('feedback/', views.submit_feedback, name='submit_feedback'),
    path('admin-tools/feedback/', views.feedback_list, name='feedback_list'),
    
    # Reports
    path('reports/', views.report_center, name='report_center'),
    path('reports/staff/csv/', views.export_staff_csv, name='export_staff_csv'),
    path('reports/attendance/pdf/', views.export_attendance_pdf, name='export_attendance_pdf'),
    path('admin-tools/settings/', views.system_settings, name='system_settings'),
]
