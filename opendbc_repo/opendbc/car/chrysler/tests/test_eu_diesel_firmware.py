"""Recorded ECU identity for the EU 2019 Grand Cherokee, opendbc issue 4101."""
import pytest

from opendbc.car import structs
from opendbc.car.chrysler.interface import CarInterface
from opendbc.car.chrysler.values import CAR, ChryslerFlags
from opendbc.car.fingerprints import FW_VERSIONS
from opendbc.car.fw_versions import match_fw_to_car

Ecu = structs.CarParams.Ecu
RECORDED = (
  (Ecu.combinationMeter, 0x742, b'68402710AB'),
  (Ecu.srs, 0x744, b'68355363AB'),
  (Ecu.abs, 0x747, b'68408639AC'),
  (Ecu.fwdRadar, 0x753, b'04672788AA'),
  (Ecu.eps, 0x75a, b'68417281AA'),
  (Ecu.engine, 0x7e0, b'68422857AD'),
  (Ecu.transmission, 0x7e1, b'68423907AB'),
)
ADDED = {b'68402710AB', b'68422857AD', b'68423907AB'}


def firmware():
  return [structs.CarParams.CarFw(ecu=ecu, address=address, fwVersion=version, brand='chrysler', bus=0)
          for ecu, address, version in RECORDED]


def test_recorded_eu_diesel_is_a_unique_exact_match():
  fw = firmware()
  assert match_fw_to_car(fw, '', allow_fuzzy=False, log=False) == (True, {CAR.JEEP_GRAND_CHEROKEE_2019})
  # The route also contains unrelated cross-brand responses at the engine's neighbor.
  fw.append(structs.CarParams.CarFw(ecu=Ecu.transmission, address=0x7e1, fwVersion=b'\xf1\0\0E\x01\x01', brand='hyundai', bus=1))
  assert match_fw_to_car(fw, '', allow_fuzzy=False, log=False) == (True, {CAR.JEEP_GRAND_CHEROKEE_2019})


@pytest.mark.parametrize('index', range(len(RECORDED)))
def test_unknown_firmware_still_refuses_exact_match(index):
  fw = firmware()
  fw[index].fwVersion = b'UNRECOGNIZED'
  assert match_fw_to_car(fw, '', allow_fuzzy=False, log=False) == (True, set())


def test_additions_are_scoped_to_the_existing_2019_jeep():
  for identity, ecus in FW_VERSIONS.items():
    found = {version for versions in ecus.values() for version in versions} & ADDED
    assert found == (ADDED if identity == CAR.JEEP_GRAND_CHEROKEE_2019 else set())


def test_diesel_stock_acc_keeps_native_limits():
  cp = CarInterface.get_params(CAR.JEEP_GRAND_CHEROKEE_2019, {b: {} for b in range(8)}, firmware(), False, False, False)
  assert cp.pcmCruise and not cp.openpilotLongitudinalControl
  assert cp.safetyConfigs[0].safetyModel == structs.CarParams.SafetyModel.chrysler
  assert cp.safetyConfigs[0].safetyParam == 0
  assert cp.minSteerSpeed == 17.5 and cp.lateralTuning.which() == 'pid'
  assert cp.flags & ChryslerFlags.HIGHER_MIN_STEERING_SPEED
  assert cp.flags & ChryslerFlags.WK2_EU_CRD
  assert not cp.flags & ChryslerFlags.STEERING_SPEED_BYPASS


def test_eu_crd_overland_loads_its_own_mass_and_torque_ceiling():
  from opendbc.car import STD_CARGO_KG
  from opendbc.car.chrysler.values import CarControllerParams
  from opendbc.car.chrysler.wk2_profile import EU_CRD_OVERLAND_AIR_CURB_KG, EU_CRD_TORQUE_MAX, GASOLINE_CURB_KG, GASOLINE_TORQUE_MAX
  empty = {b: {} for b in range(8)}
  diesel = CarInterface.get_params(CAR.JEEP_GRAND_CHEROKEE_2019, empty, firmware(), True, False, False)
  gasoline = CarInterface.get_params(CAR.JEEP_GRAND_CHEROKEE_2019, empty, [], True, False, False)
  assert diesel.flags & ChryslerFlags.WK2_EU_CRD
  assert not gasoline.flags & ChryslerFlags.WK2_EU_CRD
  assert diesel.mass == pytest.approx(EU_CRD_OVERLAND_AIR_CURB_KG + STD_CARGO_KG)
  assert gasoline.mass == pytest.approx(GASOLINE_CURB_KG + STD_CARGO_KG)
  assert diesel.wheelbase == gasoline.wheelbase == pytest.approx(2.915)
  assert CarControllerParams(diesel).TORQUE_MAX == EU_CRD_TORQUE_MAX
  assert CarControllerParams(gasoline).TORQUE_MAX == GASOLINE_TORQUE_MAX
  assert diesel.alphaLongitudinalAvailable and gasoline.alphaLongitudinalAvailable
  assert diesel.openpilotLongitudinalControl and gasoline.openpilotLongitudinalControl
  assert diesel.safetyConfigs[0].safetyParam & 16
  assert diesel.minSteerSpeed == gasoline.minSteerSpeed == 17.5
  assert list(diesel.lateralTuning.pid.kpV) == list(gasoline.lateralTuning.pid.kpV)
