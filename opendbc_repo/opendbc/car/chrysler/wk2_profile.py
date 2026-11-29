"""WK2 2019 platform profile with EU CRD and gasoline variants.

Fingerprint stays JEEP_GRAND_CHEROKEE_2019. Engine firmware selects the variant
once in `_get_params` and stores it on CarParams (flag + mass + long limits).
Driving code reads CarParams only; it does not re-check firmware.
"""

from dataclasses import dataclass

from opendbc.car.chrysler.values import CAR, ChryslerFlags

# --- Geometry and lane (common to both powertrains) ---
# OEM: Stellantis EM / Jeep AT MY19. Width is mirrors folded; mirrors-on measured.
LANE_WIDTH_M = 3.1
BODY_WIDTH_M = 1.943
MIRROR_WIDTH_M = 2.154
LENGTH_M = 4.828
WHEELBASE_M = 2.915
# Existing openpilot effective ratio for this fingerprint. OEM rack is 18.69:1;
# do not swap without a lateral retune.
STEER_RATIO = 16.7
LINE_MARGIN_M = 0.15
WEAK_LINE_PROB = 0.3
LANE_CENTERING_STRENGTH = 1.0
LANE_CHANGE_DELAY_S = 0.4

# --- Mass (curb / Masse fahrbereit). STD_CARGO_KG is added by CarInterfaceBase. ---
# US 2019 factory specs: 3.6 Limited 4WD curb 4746 lb.
GASOLINE_CURB_KG = 2153.0
# EU Overland CRD, air suspension: Jeep AT Masse fahrbereit band 2403–2522 kg;
# UK Overland kerb 2448–2573 kg. Equipped air-suspension Overland uses the top
# of the EU published band.
EU_CRD_OVERLAND_AIR_CURB_KG = 2522.0

# --- Alpha-long DAS_3 envelopes ---
# Accel and the torque *feedforward* come from Nov 28 stock-ACC logs on this CRD.
# Torque *ceiling* for CRD is OEM peak engine torque (570 Nm @ 2000 rpm, 250 hp
# MultiJet). Shadow ACC drives only reached ~381 Nm request; that is not the limit.
ACCEL_MIN = -3.5
ACCEL_MAX = 2.0
TORQUE_MIN = -52.0
EU_CRD_TORQUE_MAX = 570.0  # OEM 250 hp MultiJet peak; DBC allows up to 1547.5
# Gasoline has no measured DAS_3 request set here. Keep the prior conservative
# ceiling near US Pentastar peak (260 lb-ft ≈ 353 Nm), not the CRD OEM peak.
GASOLINE_TORQUE_MAX = 353.0
STANDSTILL_DECEL = -2.0
LONG_STEP = 1
STOCK_BRAKE_FLOOR = -1.0
BRAKE_ENTER = -0.1
BRAKE_EXIT = 0.1
# Feedforward fitted on this CRD's stock ACC (routes 0000000b / 0000000e).
TORQUE_SPEED_BP = (0., 11., 17.)
TORQUE_BASE_V = (55., 71., 124.)
TORQUE_GAIN_V = (100., 130., 165.)


@dataclass(frozen=True)
class Wk2LongLimits:
  accel_min: float
  accel_max: float
  torque_min: float
  torque_max: float
  long_step: int
  torque_speed_bp: tuple[float, ...]
  torque_base_v: tuple[float, ...]
  torque_gain_v: tuple[float, ...]


def applies(cp) -> bool:
  try:
    return cp is not None and cp.carFingerprint == CAR.JEEP_GRAND_CHEROKEE_2019
  except (AttributeError, TypeError, ValueError):
    return False


def is_eu_crd(cp) -> bool:
  try:
    return bool(applies(cp) and cp.flags & ChryslerFlags.WK2_EU_CRD)
  except (AttributeError, TypeError, ValueError):
    return False


def eu_crd_from_firmware(car_fw) -> bool:
  from opendbc.car.chrysler.values import WK2_2019_EU_DIESEL_ENGINE_FW
  return any(fw.ecu == 'engine' and fw.fwVersion in WK2_2019_EU_DIESEL_ENGINE_FW for fw in car_fw)


def curb_kg(eu_crd: bool) -> float:
  return EU_CRD_OVERLAND_AIR_CURB_KG if eu_crd else GASOLINE_CURB_KG


def long_limits(eu_crd: bool) -> Wk2LongLimits:
  return Wk2LongLimits(
    ACCEL_MIN, ACCEL_MAX, TORQUE_MIN,
    EU_CRD_TORQUE_MAX if eu_crd else GASOLINE_TORQUE_MAX,
    LONG_STEP, TORQUE_SPEED_BP, TORQUE_BASE_V, TORQUE_GAIN_V,
  )


def long_limits_for(cp) -> Wk2LongLimits | None:
  if not applies(cp):
    return None
  return long_limits(is_eu_crd(cp))


def line_anchor_m() -> float:
  half_mirror = MIRROR_WIDTH_M / 2.0
  near = half_mirror + LINE_MARGIN_M
  far = LANE_WIDTH_M - half_mirror - LINE_MARGIN_M
  return min(max(LANE_WIDTH_M / 2.0, near), far)


def min_line_clearance_m() -> float:
  return MIRROR_WIDTH_M / 2.0 + LINE_MARGIN_M


def line_center(cp):
  if not applies(cp):
    return None
  return line_anchor_m(), min_line_clearance_m()


def body_dimensions(cp):
  if not applies(cp):
    return None
  return (MIRROR_WIDTH_M, LENGTH_M)


def ignore_standstill(cp) -> bool:
  try:
    return bool(applies(cp) and cp.openpilotLongitudinalControl)
  except (AttributeError, TypeError, ValueError):
    return False


def initial_cruise_set_allowed(cp) -> bool:
  return ignore_standstill(cp)
