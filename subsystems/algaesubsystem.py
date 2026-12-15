from commands2 import Subsystem
from constants import AlgaeConstants
from rev import ClosedLoopConfig, SparkBase, SparkMax, SparkLowLevel, SparkMaxConfig


class AlgaeSubsystem(Subsystem):
    def __init__(self) -> None:
        super().__init__()

        self.motor_raise = SparkMax(
            AlgaeConstants.motor_raise, SparkMax.MotorType.kBrushless
        )

        self.motor_eat = SparkMax(
            AlgaeConstants.motor_eat, SparkMax.MotorType.kBrushless
        )

        self.closed_loop_controller = self.motor_raise.getClosedLoopController()
        self.encoder = self.motor_raise.getAbsoluteEncoder()

        self.motor_eat.setInverted(True)
        self.motor_raise.setInverted(True)

        motor_raise_config = SparkMaxConfig()
        motor_raise_config.setIdleMode(SparkMaxConfig.IdleMode.kBrake)
        motor_raise_config.closedLoop.pidf(
            AlgaeConstants.P, AlgaeConstants.I, AlgaeConstants.D, AlgaeConstants.FF
        )
        motor_raise_config.closedLoop.setFeedbackSensor(
            ClosedLoopConfig.FeedbackSensor.kPrimaryEncoder
        )
        motor_raise_config.closedLoop.IZone(AlgaeConstants.i_zone)
        motor_raise_config.closedLoop.outputRange(
            -AlgaeConstants.max_speed_motor, AlgaeConstants.max_speed_motor
        )
        self.motor_raise.configure(
            motor_raise_config,
            SparkBase.ResetMode.kNoResetSafeParameters,
            SparkBase.PersistMode.kPersistParameters,
        )

    def go_to_setpoint(self, setpoint):
        self.setpoint = setpoint
        self.closed_loop_controller.setReference(
            setpoint, SparkLowLevel.ControlType.kPosition
        )

    def kill_PID(self):
        self.motor_raise.set(0)

    def set_chomp_power(self, power):
        self.motor_eat.set(power)
