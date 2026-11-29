"""Fingerprint-time WK2 geometry. The same numbers for EU CRD and US gasoline."""
import pytest
from types import SimpleNamespace

from opendbc.car.chrysler.values import CAR
from opendbc.car.chrysler.wk2_profile import (
  LANE_WIDTH_M, LINE_MARGIN_M, MIRROR_WIDTH_M, applies, body_dimensions, ignore_standstill,
  initial_cruise_set_allowed, line_anchor_m, line_center, min_line_clearance_m,
)


def jeep(**kw):
  base = dict(carFingerprint=CAR.JEEP_GRAND_CHEROKEE_2019, openpilotLongitudinalControl=True)
  base.update(kw)
  return SimpleNamespace(**base)


def test_anchor_keeps_the_body_and_mirrors_inside_the_lane():
  center = line_anchor_m()
  half_mirror = MIRROR_WIDTH_M / 2.0
  assert center == pytest.approx(LANE_WIDTH_M / 2.0)
  assert center == pytest.approx(1.55)
  assert center >= half_mirror + LINE_MARGIN_M
  assert LANE_WIDTH_M - center >= half_mirror + LINE_MARGIN_M
  assert min_line_clearance_m() == pytest.approx(half_mirror + LINE_MARGIN_M)
  # 0.15 m remains between the mirror and each line at the anchored center.
  assert center - half_mirror == pytest.approx(LANE_WIDTH_M - center - half_mirror)
  assert center - half_mirror > LINE_MARGIN_M


def test_profile_is_the_fingerprint_not_the_powertrain():
  assert line_center(jeep()) == (line_anchor_m(), min_line_clearance_m())
  assert line_center(jeep(engine='eu-crd')) == line_center(jeep(engine='gasoline'))
  assert body_dimensions(jeep())[0] == MIRROR_WIDTH_M
  assert line_center(SimpleNamespace(carFingerprint=CAR.JEEP_GRAND_CHEROKEE)) is None
  assert body_dimensions(SimpleNamespace(carFingerprint=CAR.CHRYSLER_PACIFICA_2018_HYBRID)) is None
  assert not applies(None)


def test_standstill_and_initial_set_follow_alpha_long_only():
  assert ignore_standstill(jeep())
  assert initial_cruise_set_allowed(jeep())
  assert not ignore_standstill(jeep(openpilotLongitudinalControl=False))
  assert not initial_cruise_set_allowed(SimpleNamespace(carFingerprint=CAR.CHRYSLER_PACIFICA_2019_HYBRID,
                                                        openpilotLongitudinalControl=True))
