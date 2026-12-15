from commands2 import Subsystem
from constants import LiftConstants
from rev import ClosedLoopConfig, SparkBase, SparkMax, SparkLowLevel, SparkMaxConfig


class LiftSubsystem(Subsystem):
    def __init__(self) -> None:
        super().__init__()

        self.motor_one = SparkMax(
            LiftConstants.motor_one, SparkMax.MotorType.kBrushless
        )
        self.closed_loop_controller = self.motor_one.getClosedLoopController()
        self.encoder = self.motor_one.getAbsoluteEncoder()

        motor_one_config = SparkMaxConfig()
        motor_one_config.setIdleMode(SparkMaxConfig.IdleMode.kBrake)
        motor_one_config.closedLoop.pidf(
            LiftConstants.P, LiftConstants.I, LiftConstants.D, LiftConstants.FF
        )
        motor_one_config.closedLoop.setFeedbackSensor(
            ClosedLoopConfig.FeedbackSensor.kPrimaryEncoder
        )
        motor_one_config.closedLoop.IZone(LiftConstants.i_zone)
        motor_one_config.closedLoop.outputRange(
            -LiftConstants.max_speed_motor, LiftConstants.max_speed_motor
        )
        self.motor_one.configure(
            motor_one_config,
            SparkBase.ResetMode.kResetSafeParameters,
            SparkBase.PersistMode.kPersistParameters,
        )

        self.motor_two = SparkMax(
            LiftConstants.motor_two, SparkMax.MotorType.kBrushless
        )

        motor_two_config = SparkMaxConfig()

        # Dupe config, but follow
        motor_one_config.apply(motor_one_config)
        motor_two_config.inverted(True)
        motor_two_config.follow(LiftConstants.motor_one)
        self.motor_two.configure(
            motor_two_config,
            SparkBase.ResetMode.kResetSafeParameters,
            SparkBase.PersistMode.kPersistParameters,
        )

        self.setpoint = 0.0

    def go_to_setpoint(self, setpoint):
        self.setpoint = setpoint
        self.closed_loop_controller.setReference(
            setpoint, SparkLowLevel.ControlType.kPosition
        )

    def set_motor_power(self, power):
        self.motor_one.set(power)

    def is_at_setpoint(self):
        return (
            abs(self.setpoint - self.encoder.getPosition()) <= LiftConstants.PIDEpsilon
        )

    def is_at_lowest(self):
        return self.setpoint == LiftConstants.setpoint_store

    def periodic(self):
        pass
        # if self.limit_switch.get():
        #     self.motor_one.set(0)
