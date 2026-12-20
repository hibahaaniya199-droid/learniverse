#!/usr/bin/env python3
"""
WALKING AI ROBOT - COMPLETE CORE
Brain: emotion + language + intent + trust + memory
Body: balance + gait + obstacle avoidance + safety stop
Runs in simulation. Connect ServoDriver to real hardware later.
"""

import math, re, time
from dataclasses import dataclass, field
from collections import Counter

# ================= BRAIN =================
class Brain:
    EMOTIONS = {
        "ambition": {"ceo","global","stable","build","famous","banna"},
        "fear": {"dar","scared","afraid","fail","boards"},
        "joy": {"happy","khush","won","jeet","proud"},
        "sad": {"sad","dukhi","cry","tired"},
    }
    COMMANDS = {
        "walk": {"walk","chalo","forward","aage"},
        "stop": {"stop","ruko","ruk"},
        "left": {"left","baayein"},
        "right": {"right","daayein"},
        "back": {"back","peeche"},
        "dance": {"dance","naacho"},
    }
    HINGLISH = {"main","mujhe","hai","nahi","chahiye","banna","chalo","ruko"}

    def __init__(self):
        self.memory = []

    def process(self, text):
        words = re.findall(r"[a-z]+", text.lower())
        word_set = set(words)

        language = "hinglish" if word_set & self.HINGLISH else "english"

        emotion_scores = {e: len(word_set & w) for e, w in self.EMOTIONS.items()}
        emotion = max(emotion_scores, key=emotion_scores.get)
        if emotion_scores[emotion] == 0:
            emotion = "neutral"

        command_scores = {c: len(word_set & w) for c, w in self.COMMANDS.items()}
        command = max(command_scores, key=command_scores.get)
        if command_scores[command] == 0:
            command = "idle"

        evidence = sorted(word_set & self.COMMANDS.get(command, set()))
        trust = 0.95 if evidence else 0.50

        self.memory.append({"text": text, "emotion": emotion, "command": command})
        return {
            "language": language,
            "emotion": emotion,
            "command": command,
            "trust": trust,
            "evidence": evidence,
        }

# ================= BODY =================
@dataclass
class Joint:
    name: str
    angle: float = 0.0
    min_angle: float = -90.0
    max_angle: float = 90.0

    def move(self, angle):
        self.angle = max(self.min_angle, min(self.max_angle, angle))
        return round(self.angle, 1)

@dataclass
class RobotBody:
    # 2 legs x 3 joints + 2 arms x 2 joints + head
    joints: dict = field(default_factory=lambda: {
        "left_hip": Joint("left_hip"), "left_knee": Joint("left_knee"), "left_ankle": Joint("left_ankle"),
        "right_hip": Joint("right_hip"), "right_knee": Joint("right_knee"), "right_ankle": Joint("right_ankle"),
        "left_shoulder": Joint("left_shoulder"), "left_elbow": Joint("left_elbow"),
        "right_shoulder": Joint("right_shoulder"), "right_elbow": Joint("right_elbow"),
        "head": Joint("head", min_angle=-60, max_angle=60),
    })
    x: float = 0.0
    y: float = 0.0
    heading: float = 0.0  # degrees, 0 = forward
    battery: float = 100.0
    obstacle_distance_cm: float = 200.0  # simulated sensor

    def pose(self):
        return {name: round(j.angle, 1) for name, j in self.joints.items()}

    def set_pose(self, pose):
        for name, angle in pose.items():
            if name in self.joints:
                self.joints[name].move(angle)

# ================= GAIT ENGINE =================
class GaitEngine:
    """Sinusoidal walking gait. One full cycle = 2 steps."""
    def __init__(self, body, step_length_cm=18.0, step_height_deg=35.0):
        self.body = body
        self.step_length = step_length_cm
        self.step_height = step_height_deg

    def walk_cycle(self, steps=2, speed=1.0):
        frames = []
        total_frames = steps * 10
        for i in range(total_frames):
            phase = (i / 10) * math.pi  # 0..pi per step
            swing = math.sin(phase)
            lift = max(0.0, math.sin(phase))

            # alternate legs
            if (i // 10) % 2 == 0:
                pose = {
                    "left_hip": self.step_height * swing,
                    "left_knee": -45 * lift,
                    "left_ankle": 15 * swing,
                    "right_hip": -self.step_height * swing,
                    "right_knee": -8,
                    "right_ankle": -10 * swing,
                }
            else:
                pose = {
                    "right_hip": self.step_height * swing,
                    "right_knee": -45 * lift,
                    "right_ankle": 15 * swing,
                    "left_hip": -self.step_height * swing,
                    "left_knee": -8,
                    "left_ankle": -10 * swing,
                }
            # arm swing opposite to legs, head stable
            pose["left_shoulder"] = -20 * swing
            pose["right_shoulder"] = 20 * swing
            pose["left_elbow"] = -15
            pose["right_elbow"] = -15
            pose["head"] = 0

            self.body.set_pose(pose)
            frames.append(self.body.pose())

        distance = steps * self.step_length
        rad = math.radians(self.body.heading)
        self.body.x += distance * math.sin(rad)
        self.body.y += distance * math.cos(rad)
        self.body.battery = max(0.0, self.body.battery - steps * 0.4 * speed)
        return {"steps": steps, "distance_cm": distance, "frames": len(frames)}

    def turn(self, degrees):
        self.body.heading = (self.body.heading + degrees) % 360
        self.body.set_pose({"left_hip": 10, "right_hip": -10, "head": degrees / 3})
        self.body.battery = max(0.0, self.body.battery - 0.3)
        return {"heading": self.body.heading}

    def stop(self):
        self.body.set_pose({name: 0 for name in self.body.joints})
        return {"state": "stopped", "pose": self.body.pose()}

    def dance(self):
        for angle in (30, -30, 30, -30, 0):
            self.body.set_pose({
                "left_shoulder": angle, "right_shoulder": -angle,
                "head": angle / 2, "left_hip": angle / 3, "right_hip": -angle / 3,
            })
        self.stop()
        return {"state": "dance_complete"}

# ================= SAFETY =================
class Safety:
    MIN_OBSTACLE_CM = 25.0
    MIN_BATTERY = 10.0

    @classmethod
    def check(cls, body, command):
        if body.battery <= cls.MIN_BATTERY:
            return False, "LOW_BATTERY"
        if command == "walk" and body.obstacle_distance_cm < cls.MIN_OBSTACLE_CM:
            return False, "OBSTACLE_TOO_CLOSE"
        return True, "OK"

# ================= ROBOT =================
class WalkingAIRobot:
    def __init__(self):
        self.brain = Brain()
        self.body = RobotBody()
        self.gait = GaitEngine(self.body)

    def execute(self, text):
        thought = self.brain.process(text)
        command = thought["command"]

        # low trust = do not move
        if command != "idle" and thought["trust"] < 0.6:
            return {**thought, "action": "refused_low_trust", "status": self.status()}

        safe, reason = Safety.check(self.body, command)
        if not safe:
            self.gait.stop()
            return {**thought, "action": "safety_stop", "reason": reason, "status": self.status()}

        if command == "walk":
            result = self.gait.walk_cycle(steps=4)
        elif command == "back":
            self.gait.turn(180)
            result = self.gait.walk_cycle(steps=2)
            self.gait.turn(180)
        elif command == "left":
            result = self.gait.turn(-90)
        elif command == "right":
            result = self.gait.turn(90)
        elif command == "dance":
            result = self.gait.dance()
        else:
            result = self.gait.stop()

        return {**thought, "action": command, "result": result, "status": self.status()}

    def status(self):
        return {
            "position_cm": (round(self.body.x, 1), round(self.body.y, 1)),
            "heading_deg": self.body.heading,
            "battery_percent": round(self.body.battery, 1),
            "obstacle_cm": self.body.obstacle_distance_cm,
        }

# ================= MAIN =================
if __name__ == "__main__":
    robot = WalkingAIRobot()
    tests = [
        "chalo aage",
        "walk forward",
        "left",
        "walk",
        "dance",
        "ruko",
    ]
    for test in tests:
        print("\nUSER:", test)
        print(robot.execute(test))

    # safety test
    robot.body.obstacle_distance_cm = 10
    print("\nUSER: walk  [obstacle at 10cm]")
    print(robot.execute("walk"))
v
