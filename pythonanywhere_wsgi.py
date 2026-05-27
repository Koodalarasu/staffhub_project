# ==============================================================================
# PYTHONANYWHERE WSGI CONFIGURATION FILE TEMPLATE
# ==============================================================================
# Instructions:
# 1. On PythonAnywhere, go to the 'Web' tab.
# 2. Under 'Code', click the link to edit the 'WSGI configuration file'.
# 3. Delete everything in that file and paste this entire code block.
# 4. Save the file and reload your web app.
# ==============================================================================

import os
import sys

# Path to your project directory
path = '/home/koodal/staffhub_project'
if path not in sys.path:
    sys.path.append(path)

# Set the Django settings module
os.environ['DJANGO_SETTINGS_MODULE'] = 'staffhub_project.settings'

# Import and set up the WSGI application callable
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
