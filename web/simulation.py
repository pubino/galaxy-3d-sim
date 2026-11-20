"""The original Galaxy 3D drift, softened Newtonian force, and kick."""

import json
from math import isfinite, sqrt, tau
from typing import TypedDict, cast

G = 1.177e-4
R0 = 0.01
MIN_CUBE = R0 * R0 * R0
Vector = list[float]


class Preset(TypedDict):
    bodies: list[list[float]]
    paths: list[list[list[float]]]


class Simulation:
    def __init__(self, preset: Preset, dt: float) -> None:
        bodies = preset["bodies"]
        self.masses = [row[0] for row in bodies]
        self.radii = [row[1] for row in bodies]
        self.colors = [int(row[2]) for row in bodies]
        self.positions = [row[3:6] for row in bodies]
        self.velocities = [row[6:9] for row in bodies]
        self.acceleration = [[0.0] * 3 for _ in bodies]
        self.paths = preset["paths"]
        self.dt = dt
        self.time = 0.0
        self.steps = 0

    def force(self, positions: list[Vector]) -> list[Vector]:
        values = []
        for target, (x, y, z) in enumerate(positions):
            ax = ay = az = 0.0
            for source, ((i, j, k), mass) in enumerate(
                zip(positions, self.masses, strict=True)
            ):
                if source == target:
                    continue
                dx, dy, dz = x - i, y - j, z - k
                distance = sqrt(dx * dx + dy * dy + dz * dz)
                cube = max(distance * distance * distance, MIN_CUBE)
                ax -= G * mass * dx / cube
                ay -= G * mass * dy / cube
                az -= G * mass * dz / cube
            values.append([ax, ay, az])
        return values

    def advance(self, steps: int) -> None:
        if type(steps) is not int or not 1 <= steps <= 500:
            raise ValueError("Use 1 to 500 steps per update.")
        for _ in range(steps):
            positions = [
                [x + v * self.dt for x, v in zip(point, velocity, strict=True)]
                for point, velocity in zip(self.positions, self.velocities, strict=True)
            ]
            acceleration = self.force(positions)
            velocities = [
                [v + a * self.dt for v, a in zip(velocity, change, strict=True)]
                for velocity, change in zip(self.velocities, acceleration, strict=True)
            ]
            if not all(isfinite(x) for row in positions + velocities for x in row):
                raise ValueError("The integrator exceeded its numerical range.")
            self.positions, self.velocities, self.acceleration = (
                positions,
                velocities,
                acceleration,
            )
            self.steps += 1
            self.time += self.dt

    def energy(self) -> float | None:
        kinetic = potential = 0.0
        for i, ((x, y, z), (vx, vy, vz), mass) in enumerate(
            zip(self.positions, self.velocities, self.masses, strict=True)
        ):
            kinetic += mass * (vx * vx + vy * vy + vz * vz) / 2
            for j in range(i + 1, len(self.positions)):
                x2, y2, z2 = self.positions[j]
                dx, dy, dz = x - x2, y - y2, z - z2
                distance = sqrt(dx * dx + dy * dy + dz * dz)
                if distance == 0:
                    return None
                potential -= G * mass * self.masses[j] / distance
        result = kinetic + potential
        return result if isfinite(result) else None

    def frame(self) -> tuple[int, float, float, float | None, list[Vector]]:
        return self.steps, self.time / tau, 0.0, self.energy(), self.positions

    def reference(self) -> tuple[list[float], list[int], list[list[list[float]]]]:
        return self.radii, self.colors, self.paths

    def set_timing(self, dt: float) -> None:
        self.dt = time_step(dt)


def time_step(value: object) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not 1e-8 <= value <= 0.2
    ):
        raise ValueError("Use a time step from 0.00000001 to 0.2.")
    return float(value)


def create(parameters: str, exported: str) -> Simulation:
    options = json.loads(parameters)
    if not isinstance(options, dict):
        raise ValueError("Choose a preset and time step.")
    return Simulation(cast(Preset, json.loads(exported)), time_step(options.get("dt")))
