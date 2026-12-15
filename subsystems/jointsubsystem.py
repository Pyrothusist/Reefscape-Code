from commands2 import Subsystem
from constants import JointConstants
from rev import ClosedLoopConfig, SparkBase, SparkMax, SparkLowLevel, SparkMaxConfig


class JointSubsystem(Subsystem):
    def __init__(self) -> None:
        super().__init__()

        self.motor = SparkMax(JointConstants.motor, SparkMax.MotorType.kBrushless)

        self.closed_loop_controller = self.motor.getClosedLoopController()
        self.encoder = self.motor.getAbsoluteEncoder()

        motor_config = SparkMaxConfig()
        motor_config.setIdleMode(SparkMaxConfig.IdleMode.kBrake)
        motor_config.closedLoop.pidf(
            JointConstants.P, JointConstants.I, JointConstants.D, JointConstants.FF
        )
        motor_config.closedLoop.setFeedbackSensor(
            ClosedLoopConfig.FeedbackSensor.kPrimaryEncoder
        )
        motor_config.closedLoop.IZone(JointConstants.i_zone)
        motor_config.closedLoop.outputRange(
            -JointConstants.max_speed_motor, JointConstants.max_speed_motor
        )
        motor_config.inverted(True)
        self.motor.configure(
            motor_config,
            SparkBase.ResetMode.kResetSafeParameters,
            SparkBase.PersistMode.kPersistParameters,
        )

        self.setpoint = 0.0

    def go_to_setpoint(self, setpoint):
        self.setpoint = setpoint
        self.closed_loop_controller.setReference(
            setpoint, SparkLowLevel.ControlType.kPosition
        )

    def is_at_setpoint(self):
        return (
            abs(self.setpoint - self.encoder.getPosition()) <= JointConstants.PIDEpsilon
        )
