"""Shared prelude injected into the Python learner runtime."""

ROBOT_API = """
class ExpeditionRobot:
    def move_forward(self):
        print("EAST")
    def move(self, direction):
        print(direction.upper())
    def collect_crystal(self):
        print("COLLECT")

robot = ExpeditionRobot()
"""
