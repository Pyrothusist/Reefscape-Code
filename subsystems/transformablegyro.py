
from commands2 import Subsystem
import navx
import wpilib

class TransformableGyro(Subsystem):

    def __init__(self):
        self.gyro = navx.AHRS(navx.AHRS.NavXComType.kMXP_SPI)
        self.rotation_offset = 0.0

    def getAngle(self):
        return (self.gyro.getAngle()-self.rotation_offset+360) % 360

    def reset(self):
        self.gyro.reset()
        self.rotation_offset = 0.0

    def fakeReset(self, angle):
        self.gyro.reset()
        self.rotation_offset = angle
