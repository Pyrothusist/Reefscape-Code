from commands2 import Subsystem
from constants import GrabberConstants
from rev import ClosedLoopConfig, SparkBase, SparkMax, SparkLowLevel, SparkMaxConfig



class GrabberSubsystem(Subsystem):
    def __init__(self) -> None:
        super().__init__()

        self.motor = SparkMax(
            GrabberConstants.motor, SparkMax.MotorType.kBrushless
        )

        self.closed_loop_controller = self.motor.getClosedLoopController()
        self.encoder = self.motor.getEncoder() 
        
        motor_config = SparkMaxConfig()
        motor_config.setIdleMode(SparkMaxConfig.IdleMode.kBrake)
        motor_config.closedLoop.pidf(
            GrabberConstants.P, GrabberConstants.I, GrabberConstants.D, GrabberConstants.FF
        )
        motor_config.closedLoop.setFeedbackSensor(
            ClosedLoopConfig.FeedbackSensor.kPrimaryEncoder
        )
        motor_config.closedLoop.IZone(GrabberConstants.i_zone)
        motor_config.closedLoop.outputRange(
            -GrabberConstants.max_speed_motor, GrabberConstants.max_speed_motor
        )
        self.motor.configure(
            motor_config,
            SparkBase.ResetMode.kResetSafeParameters,
            SparkBase.PersistMode.kPersistParameters
        )


    def go_to_setpoint(self, setpoint):
            self.setpoint = setpoint
            self.closed_loop_controller.setReference(
            setpoint, SparkLowLevel.ControlType.kPosition
        )
            
    def set_power(self, power):
        self.motor.set(power)
    
    def reset_encoder(self):
        self.encoder.setPosition(0.0)
        
    def is_at_setpoint(self):
        return abs(self.setpoint - self.encoder.getPosition()) <= GrabberConstants.PIDEpsilon