#!/usr/bin/env python3

import argparse
import math
import time

import rclpy
from rclpy.parameter import Parameter
from rclpy.signals import SignalHandlerOptions

from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import (
    BasicNavigator,
    TaskResult,
    RunningTask,
)


GOALS = {
    "B": (4.0, 2.6, 0.0),
    "D": (3.2, -2.5, 0.0),
    "C": (-1.8, -2.8, 0.0),
}


def create_pose(navigator, x, y, yaw):
    pose = PoseStamped()
    pose.header.frame_id = "map"
    pose.header.stamp = navigator.get_clock().now().to_msg()

    pose.pose.position.x = x
    pose.pose.position.y = y
    pose.pose.orientation.z = math.sin(yaw / 2.0)
    pose.pose.orientation.w = math.cos(yaw / 2.0)

    return pose


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--goals",
        nargs="+",
        choices=list(GOALS),
        default=["B", "D", "C"],
    )
    args = parser.parse_args()

    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    nav = BasicNavigator()

    nav.set_parameters([
        Parameter("use_sim_time", value=True)
    ])

    active = False

    try:
        deadline = time.monotonic() + 15.0

        while nav.get_clock().now().nanoseconds == 0:
            if time.monotonic() >= deadline:
                print("ERROR: Simulation clock unavailable")
                return 1

            rclpy.spin_once(nav, timeout_sec=0.2)

        for name in args.goals:
            x, y, yaw = GOALS[name]
            pose = create_pose(nav, x, y, yaw)

            print(f"\n=== GOAL {name}: ({x}, {y}) ===", flush=True)

            wall_start = time.monotonic()
            sim_start = nav.get_clock().now().nanoseconds

            task = nav.goToPose(pose)

            if not task or task == RunningTask.NONE:
                print(f"Goal {name}: REJECTED")
                return 1

            active = True
            last_feedback = None
            last_print = 0.0

            while not nav.isTaskComplete(task=task):
                feedback = nav.getFeedback(task=task)

                if feedback is not None:
                    last_feedback = feedback

                sim_elapsed = (
                    nav.get_clock().now().nanoseconds - sim_start
                ) / 1e9

                wall_elapsed = time.monotonic() - wall_start

                if feedback is not None and wall_elapsed - last_print >= 5:
                    print(
                        f"Goal {name}: "
                        f"remaining={feedback.distance_remaining:.2f} m, "
                        f"recoveries={feedback.number_of_recoveries}",
                        flush=True,
                    )
                    last_print = wall_elapsed

                if sim_elapsed > 180 or wall_elapsed > 1200:
                    nav.cancelTask()
                    active = False
                    print(f"Goal {name}: TIMEOUT")
                    return 1

            active = False
            result = nav.getResult()

            print(f"Goal {name}: {result.name}", flush=True)

            if last_feedback is not None:
                t = last_feedback.navigation_time
                duration = t.sec + t.nanosec / 1e9

                print(f"Navigation time: {duration:.2f} s")
                print(f"Recoveries: {last_feedback.number_of_recoveries}")
                print(
                    f"Distance remaining: "
                    f"{last_feedback.distance_remaining:.3f} m"
                )

            if result != TaskResult.SUCCEEDED:
                print(f"Task error: {nav.getTaskError()}")
                return 1

        print("\nALL REQUESTED GOALS SUCCEEDED")
        return 0

    except KeyboardInterrupt:
        if active:
            nav.cancelTask()
        print("\nNavigation interrupted")
        return 130

    finally:
        nav.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    raise SystemExit(main())
