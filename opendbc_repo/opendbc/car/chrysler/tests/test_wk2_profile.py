"""WK2 geometry is common; mass and torque ceiling follow the powertrain variant."""
import pytest
from types import SimpleNamespace

from opendbc.car.chrysler.values import CAR, ChryslerFlags
from opendbc.car.chrysler.wk2_profile import (
  EU_CRD_OVERLAND_AIR_CURB_KG, EU_CRD_TORQUE_MAX, GASOLINE_CURB_KG, GASOLINE_TORQUE_MAX,
  LANE_WIDTH_M, LINE_MARGIN_M, MIRROR_WIDTH_M, WHEELBASE_M, applies, body_dimensions,
  curb_kg, ignore_standstill, initial_cruise_set_allowed, line_anchor_m, line_center,
  long_limits, min_line_clearance_m,
)


def jeep(**kw):
  base = dict(carFingerprint=CAR.JEEP_GRAND_CHEROKEE_2019, openpilotLongitudinalControl=True, flags=0)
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


def test_geometry_is_shared_mass_and_torque_are_not():
  assert WHEELBASE_M == pytest.approx(2.915)
  assert curb_kg(True) == EU_CRD_OVERLAND_AIR_CURB_KG == pytest.approx(2522.0)
  assert curb_kg(False) == GASOLINE_CURB_KG == pytest.approx(2153.0)
  assert long_limits(True).torque_max == EU_CRD_TORQUE_MAX == pytest.approx(570.0)
  assert long_limits(False).torque_max == GASOLINE_TORQUE_MAX == pytest.approx(353.0)
  assert long_limits(True).torque_base_v == long_limits(False).torque_base_v
  assert line_center(jeep()) == line_center(jeep(flags=int(ChryslerFlags.WK2_EU_CRD)))
  assert body_dimensions(jeep())[0] == MIRROR_WIDTH_M
  assert not applies(None)


def test_standstill_and_initial_set_follow_alpha_long_only():
  assert ignore_standstill(jeep())
  assert initial_cruise_set_allowed(jeep())
  assert not ignore_standstill(jeep(openpilotLongitudinalControl=False))
  assert not initial_cruise_set_allowed(SimpleNamespace(carFingerprint=CAR.CHRYSLER_PACIFICA_2019_HYBRID,
                                                        openpilotLongitudinalControl=True))
