"""
Application Entry Point
Topic 11: Development of Student Grade Management and Academic Performance Tracking Software
Course: Programming with Python (IIT3241) - East Asia University of Technology
"""

import database
import auth_ui
import main_ui


def start_application():
    # Initialize SQLite database and populate representative sample data if empty
    database.seed_sample_data()

    def on_authenticated(user_record):
        main_ui.open_main_window(user_record, on_logout=start_application)

    auth_ui.open_auth_window(on_login_success=on_authenticated)


if __name__ == "__main__":
    start_application()
