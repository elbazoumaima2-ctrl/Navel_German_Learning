
from abc import ABC, abstractmethod


class RobotInterface(ABC):

    @abstractmethod
    def speak(self, text, emotion="neutral"):
        pass

    @abstractmethod
    def listen(self):
        pass

    @abstractmethod
    def set_emotion(self, emotion):
        pass

    @abstractmethod
    def set_input_mode(self, mode):
        pass

    @abstractmethod
    def get_input_mode(self):
        pass

    @abstractmethod
    def get_input(self, prompt="Student: "):
        pass
