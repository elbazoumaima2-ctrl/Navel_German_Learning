
from learning.profile import StudentProfile


class StudentSession:

    def __init__(self):
        self.profiles = StudentProfile()
        self.current_student = None

    def register(self, name, level="B1"):

        self.current_student = self.profiles.create_profile(
            name, level
        )

        return self.current_student

    def login(self, student_id):

        student_id = student_id.strip().lower()

        self.current_student = self.profiles.get_profile(
            student_id
        )

        return self.current_student

    def is_logged_in(self):

        return self.current_student is not None

    def get_student_id(self):

        if self.is_logged_in():
            return self.current_student["student_id"]

        return None

    def get_name(self):

        if self.is_logged_in():
            return self.current_student["name"]

        return None

    def get_level(self):

        if self.is_logged_in():

            self.current_student = self.profiles.get_profile(
                self.get_student_id()
            )

            return self.current_student["level"]

        return None

    def logout(self):

        self.current_student = None
