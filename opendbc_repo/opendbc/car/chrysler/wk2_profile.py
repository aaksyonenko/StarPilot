"""Shared WK2 2019 constants for the US gasoline and EU CRD Grand Cherokees.

Both powertrains use fingerprint JEEP_GRAND_CHEROKEE_2019. These values are
chosen once from that fingerprint. Driving code must not branch on engine
firmware.
"""

from opendbc.car.chrysler.values import CAR

# 2019 Grand Cherokee (WK2). Widths are the published body and body-with-mirrors.
# 3.1 m is the lane width this car holds when both lines are visible, not the car.
LANE_WIDTH_M = 3.1
BODY_WIDTH_M = 1.943
MIRROR_WIDTH_M = 2.154
LENGTH_M = 4.822
LINE_MARGIN_M = 0.15
# A second line below this is not a lane line. The centering tracker already
# ignores anything under its 0.6 good-line threshold, which covers this.
WEAK_LINE_PROB = 0.3
LANE_CENTERING_STRENGTH = 1.0
LANE_CHANGE_DELAY_S = 0.4


def applies(cp) -> bool:
  try:
    return cp is not None and cp.carFingerprint == CAR.JEEP_GRAND_CHEROKEE_2019
  except (AttributeError, TypeError, ValueError):
    return False


def line_anchor_m() -> float:
  """Lane-center distance from the one visible line, with mirror clearance.

  The center stays at half the 3.1 m lane, and never closer to either line than
  the mirror half-width plus the margin. That keeps the body and the outside
  mirrors out of the neighboring lane.
  """
  half_mirror = MIRROR_WIDTH_M / 2.0
  near = half_mirror + LINE_MARGIN_M
  far = LANE_WIDTH_M - half_mirror - LINE_MARGIN_M
  return min(max(LANE_WIDTH_M / 2.0, near), far)


def min_line_clearance_m() -> float:
  return MIRROR_WIDTH_M / 2.0 + LINE_MARGIN_M


def line_center(cp):
  """(spacing from the visible line, minimum clearance) or None for other cars."""
  if not applies(cp):
    return None
  return line_anchor_m(), min_line_clearance_m()


def body_dimensions(cp):
  """Width including mirrors, length. None for other Chrysler fingerprints."""
  if not applies(cp):
    return None
  return (MIRROR_WIDTH_M, LENGTH_M)


def ignore_standstill(cp) -> bool:
  """WK2 alpha long launches from the lead, not the stock ACC standstill bit."""
  try:
    return bool(applies(cp) and cp.openpilotLongitudinalControl)
  except (AttributeError, TypeError, ValueError):
    return False


def initial_cruise_set_allowed(cp) -> bool:
  """SET+, SET−, and RES may be the first engage. No powertrain check."""
  return ignore_standstill(cp)
