"""Módulo [MODELO] QMETA-02: Presupuesto óptico multicapa (4 capas DQNN) y barrera térmica criogénica."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class OpticalBudgetResult:
    """Resultado del balance de pérdidas ópticas y SNR del canal [MODELO]."""

    n_layers: int
    total_loss_db: float
    linear_transmission: float
    effective_snr_db: float
    requires_compensation: bool


@dataclass(frozen=True)
class CryoThermalStatus:
    """Estado de estabilidad criogénica frente a la barrera de 0.5 K [MODELO]."""

    temperature_k: float
    snspd_efficiency: float
    effective_squeezing_db: float
    dark_counts_cps: float
    alert_level: str


def compute_cascade_optical_budget(
    n_layers: int = 4,
    include_cryo_fiber_loss: bool = False,
    base_snr_1layer_db: float = 143.36,
) -> OpticalBudgetResult:
    """Calcula el presupuesto óptico acumulado para n_layers capas DQNN en cascada [MODELO].

    Para n_layers=1 sin pérdida de fibra externa reproduce -3.55 dB (44.16% transmisión).
    Para n_layers=4 extiende la atenuación difractiva (-0.90 dB/capa) a las 4 capas.
    """
    if n_layers < 1:
        raise ValueError("n_layers debe ser >= 1.")

    grating_in_db = -0.80
    waveguide_ppln_db = -0.50
    ntc_pe_db = -0.50
    dqnn_per_layer_db = -0.90
    grating_out_db = -0.80
    snspd_interface_db = -0.05
    cryo_fiber_db = -0.76 if include_cryo_fiber_loss else 0.0

    total_loss_db = (
        grating_in_db
        + waveguide_ppln_db
        + ntc_pe_db
        + (n_layers * dqnn_per_layer_db)
        + grating_out_db
        + snspd_interface_db
        + cryo_fiber_db
    )
    linear_transmission = 10.0 ** (total_loss_db / 10.0)

    # Desviación de SNR respecto al punto de referencia de 1 capa (-3.55 dB -> 143.36 dB)
    delta_loss_db = total_loss_db - (-3.55)
    effective_snr_db = base_snr_1layer_db + delta_loss_db
    requires_compensation = linear_transmission < 0.25

    return OpticalBudgetResult(
        n_layers=n_layers,
        total_loss_db=round(total_loss_db, 4),
        linear_transmission=round(linear_transmission, 6),
        effective_snr_db=round(effective_snr_db, 2),
        requires_compensation=requires_compensation,
    )


def evaluate_cryo_thermal_barrier(temperature_k: float) -> CryoThermalStatus:
    """Modela la caída de eficiencia SNSPD (MoSi) y squeezing por encima de 0.5 K [MODELO].

    Unidades SI: temperature_k en Kelvin (K).
    """
    if temperature_k <= 0.0:
        raise ValueError("La temperatura absoluta (K) debe ser estrictamente positiva.")

    nominal_eff = 0.987
    nominal_squeezing_db = 6.1
    nominal_dark_cps = 0.008

    if temperature_k <= 0.35:
        return CryoThermalStatus(
            temperature_k=temperature_k,
            snspd_efficiency=nominal_eff,
            effective_squeezing_db=nominal_squeezing_db,
            dark_counts_cps=nominal_dark_cps,
            alert_level="NOMINAL",
        )

    if temperature_k <= 0.50:
        # Deriva térmica leve antes de cruzar la barrera crítica de 0.5 K
        delta_t = temperature_k - 0.35
        eff = nominal_eff * math.exp(-0.15 * delta_t)
        sq = max(0.0, nominal_squeezing_db - 1.2 * delta_t)
        dark = nominal_dark_cps * math.exp(3.0 * delta_t)
        return CryoThermalStatus(
            temperature_k=temperature_k,
            snspd_efficiency=round(eff, 4),
            effective_squeezing_db=round(sq, 3),
            dark_counts_cps=round(dark, 4),
            alert_level="ALERTA_PREVENTIVA",
        )

    # Por encima de 0.5 K: caída abrupta de superconductividad MoSi y compresión cuántica
    excess_t = temperature_k - 0.50
    eff_drop = nominal_eff * math.exp(-0.15 * 0.15) * (1.0 / (1.0 + math.exp(8.0 * (excess_t - 0.25))))
    sq_drop = max(0.0, (nominal_squeezing_db - 0.18) * math.exp(-3.5 * excess_t))
    dark_rise = nominal_dark_cps * math.exp(3.0 * 0.15 + 10.0 * min(excess_t, 2.0))

    return CryoThermalStatus(
        temperature_k=temperature_k,
        snspd_efficiency=round(eff_drop, 4),
        effective_squeezing_db=round(sq_drop, 3),
        dark_counts_cps=round(dark_rise, 4),
        alert_level="CRITICO_BARRERA_TERMICA",
    )
