"""Módulo [MODELO] QMETA-04: Balanza energética criogénica (0.3 K) y escalado por multiplexación."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CryoEnergyBalanceResult:
    chip_energy_per_op_j: float
    gpu_mac_energy_j: float
    direct_chip_gain_x: float
    cryostat_power_w: float
    throughput_inf_per_s: float
    system_energy_per_op_j: float
    breakeven_inf_per_s: float
    beats_gpu_at_system_level: bool


@dataclass(frozen=True)
class MultiplexingScalingResult:
    base_pillars: int
    n_wavelength_channels: int
    n_time_slots: int
    wafer_area_scale: float
    effective_parameters: int
    effective_latency_us: float


def evaluate_cryogenic_energy_balance(
    throughput_inf_per_s: float,
    cryostat_power_w: float = 500.0,
    chip_energy_per_op_j: float = 1.2e-16,
    gpu_mac_energy_j: float = 10.0e-12,
    ops_per_inference: float = 1.0,
) -> CryoEnergyBalanceResult:
    """Evalúa la paradoja energética criogénica (chip pasivo vs. compresor He-3 a 0.3 K) [MODELO].

    Nota: `cryostat_power_w` representa el orden de magnitud (cientos de vatios continuos)
    [NO_CONFIRMADO: consumo_exacto_criostato_W].
    """
    if throughput_inf_per_s <= 0:
        raise ValueError("throughput_inf_per_s (Hz) debe ser > 0.")
    if cryostat_power_w < 0:
        raise ValueError("cryostat_power_w (W) debe ser >= 0.")
    if chip_energy_per_op_j <= 0 or gpu_mac_energy_j <= 0 or ops_per_inference <= 0:
        raise ValueError("Las energías (J) y operaciones deben ser > 0.")

    direct_gain = gpu_mac_energy_j / chip_energy_per_op_j
    cryo_energy_per_inf = cryostat_power_w / throughput_inf_per_s
    system_energy_per_inf = (chip_energy_per_op_j * ops_per_inference) + cryo_energy_per_inf

    gpu_energy_per_inf = gpu_mac_energy_j * ops_per_inference
    breakeven_hz = cryostat_power_w / max(
        gpu_energy_per_inf - (chip_energy_per_op_j * ops_per_inference), 1e-30
    )

    return CryoEnergyBalanceResult(
        chip_energy_per_op_j=chip_energy_per_op_j,
        gpu_mac_energy_j=gpu_mac_energy_j,
        direct_chip_gain_x=direct_gain,
        cryostat_power_w=cryostat_power_w,
        throughput_inf_per_s=throughput_inf_per_s,
        system_energy_per_op_j=system_energy_per_inf,
        breakeven_inf_per_s=breakeven_hz,
        beats_gpu_at_system_level=system_energy_per_inf < gpu_energy_per_inf,
    )


def evaluate_spatiotemporal_multiplexing(
    n_wavelength_channels: int = 16,
    n_time_slots: int = 64,
    wafer_area_scale: float = 4.0,
    base_pillars: int = 3136,
    base_latency_us: float = 0.410,
) -> MultiplexingScalingResult:
    """Estima el escalado de parámetros efectivos mediante multiplexación espacio-temporal [MODELO]."""
    if n_wavelength_channels < 1 or n_time_slots < 1 or base_pillars < 1:
        raise ValueError("Los canales, ranuras temporales y pilares base deben ser >= 1.")
    if wafer_area_scale <= 0 or base_latency_us <= 0:
        raise ValueError("wafer_area_scale y base_latency_us deben ser > 0.")

    effective_params = int(round(base_pillars * wafer_area_scale * n_wavelength_channels * n_time_slots))
    effective_latency = base_latency_us * n_time_slots

    return MultiplexingScalingResult(
        base_pillars=base_pillars,
        n_wavelength_channels=n_wavelength_channels,
        n_time_slots=n_time_slots,
        wafer_area_scale=wafer_area_scale,
        effective_parameters=effective_params,
        effective_latency_us=effective_latency,
    )
