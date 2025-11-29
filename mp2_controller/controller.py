"""This file is the main controller file.

Here, you will design the controller for your for the adaptive cruise control system.
"""

from mp2_simulator.simulator import Observation, Mode

from typing import Tuple


# NOTE: Very important that the class name remains the same
class Controller:
    def __init__(self, distance_threshold: float):
        self.distance_threshold = distance_threshold
        self._prev_dist = None

    def _cruise(self, obs: Observation) -> Tuple[float, Mode]:
        if obs.ego_velocity > obs.desired_speed:
            command = 0.
        elif obs.ego_velocity > 3/4 * obs.desired_speed:
            command = 7.
        else:
            command = 10.

        return (command, Mode.CRUISING)
    
    def _stateless_follow(self, obs: Observation) -> Tuple[float, Mode]:
        if obs.distance_to_lead < 3 * self.distance_threshold:
            command = -10.
        elif obs.distance_to_lead < 5 * self.distance_threshold:
            command = -7.
        elif obs.distance_to_lead < 10 * self.distance_threshold:
            command = -5.
        else:
            command = -3.

        return (command, Mode.FOLLOWING)
    
    def _statefull_follow(self, obs: Observation) -> Tuple[float, Mode]:
        ttl = 0.1 * (obs.distance_to_lead - 4.) / (self._prev_dist - obs.distance_to_lead)
        if ttl >= 0:
            if ttl < 5.:
                command = -10.
            elif ttl < 7.:
                command = -5.
            elif ttl < 9.:
                command = -3.
            else:
                command = 0.
        else:
            if ttl > -3.:
                command = 10.
            elif ttl > -6.:
                command = 5.
            elif ttl > -9.:
                command = 3.
            else:
                command = 0.

        return (command, Mode.FOLLOWING)


    def run_step(self, obs: Observation) -> Tuple[float, Mode]:
        """This is the main run step of the controller.

        Here, you will have to read in the observations `obs`, process it, and output an
        acceleration value and the operation mode.
        
        The acceleration value must be some value between -10.0 and 10.0.

        For the operation mode output True when "following" and False when "cruising".

        Note that the acceleration value is really some control input that is used
        internally to compute the throttle an brake values of the car.

        Below is some example code where the car just outputs the control value 10.0
        """

        ego_velocity = obs.ego_velocity
        desired_speed = obs.desired_speed
        dist_to_lead = obs.distance_to_lead

        if dist_to_lead < 40:
            if self._prev_dist is None:
                result = self._stateless_follow(obs)
            else:
                result = self._statefull_follow(obs)
        else:
            result = self._cruise(obs)
            
        if dist_to_lead < float('inf'):
            self._prev_dist = dist_to_lead
        else:
            self._prev_dist = None

        return result

