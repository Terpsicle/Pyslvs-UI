# -*- coding: utf-8 -*-

"""Velocity and acceleration of a path at a real input speed."""

from __future__ import annotations

__author__ = "Pyslvs contributors"
__license__ = "AGPL"

from typing import Dict, Mapping, NamedTuple, Sequence, Tuple
from numpy import arange, array, ndarray
from pyslvs import VPoint, path_motion
from pyslvs.optimization import derivative

_Coord = Tuple[float, float]
_Paths = Sequence[Sequence[_Coord]]
_SliderPaths = Mapping[int, Sequence[_Coord]]


class Motion(NamedTuple):
    """Motion of all joints. The lengths are in the unit of the drawing (mm),
    and the time is in seconds."""
    time: ndarray
    vel: Dict[int, ndarray]
    acc: Dict[int, ndarray]
    vel_slot: Dict[int, ndarray]
    acc_slot: Dict[int, ndarray]
    # False if it is estimated from the samples of the path
    exact: bool


def get_motion(
    vpoints: Sequence[VPoint],
    inputs: Sequence[Tuple[int, int]],
    path: _Paths,
    slider_path: _SliderPaths,
    rpm: float,
    interval: float
) -> Motion:
    """Solve the motion from the link equations.

    If the path does not belong to the current mechanism, such as an imported
    path, or a path recorded before an edit, estimate it from the samples.
    `interval` is the input step between two samples, in degrees.
    """
    speed = rpm * 6
    try:
        time, vel, acc = path_motion(vpoints, inputs, path, slider_path, speed)
    except ValueError:
        dt = interval / speed

        def estimate(paths) -> Tuple[Dict[int, ndarray], Dict[int, ndarray]]:
            v = {i: derivative(array(p, dtype=float)) / dt for i, p in paths}
            return v, {i: derivative(p) / dt for i, p in v.items()}

        return Motion(arange(max(len(p) for p in path)) * dt,
                      *estimate(enumerate(path)),
                      *estimate(slider_path.items()), False)
    return Motion(
        time,
        {i: vel[:, i, 1] for i in range(len(path))},
        {i: acc[:, i, 1] for i in range(len(path))},
        {i: vel[:, i, 0] for i in slider_path},
        {i: acc[:, i, 0] for i in slider_path},
        True
    )
