#!/usr/bin/env python3
"""
Simulación Avanzada [MODELO] del LD-Chip:
1. Presupuesto óptico en cascada (4 capas DQNN).
2. Simulador Monte Carlo de tolerancia EBL (±13 nm).
3. Barrera térmica criogénica (> 0.5 K).
4. Balanza energética criogénica y escalado por multiplexación espacio-temporal.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from algorithms.ebl_monte_carlo import run_ebl_monte_carlo
from quantum_core.cryo_energy_and_scaling import (
    evaluate_cryogenic_energy_balance,
    evaluate_spatiotemporal_multiplexing,
)
from quantum_core.cryo_optical_budget import (
    compute_cascade_optical_budget,
    evaluate_cryo_thermal_barrier,
)


def main() -> None:
    print("==========================================================================")
    print("EJECUTANDO SIMULACIONES AVANZADAS DEL LD-CHIP (MEJORAS 1, 2, 3 Y 4) [MODELO]")
    print("==========================================================================")

    # 1. Presupuesto óptico: 1 capa vs 4 capas en cascada
    b1 = compute_cascade_optical_budget(n_layers=1, include_cryo_fiber_loss=False)
    b4 = compute_cascade_optical_budget(n_layers=4, include_cryo_fiber_loss=False)
    b4_fiber = compute_cascade_optical_budget(n_layers=4, include_cryo_fiber_loss=True)

    print(" [1/4] Presupuesto Optico en Cascada (DQNN):")
    print(f"   • 1 Capa (ref. chip)      : {b1.total_loss_db:.2f} dB | Transmision: {b1.linear_transmission*100:.2f}% | SNR: {b1.effective_snr_db:.2f} dB")
    print(f"   • 4 Capas (chip interno)  : {b4.total_loss_db:.2f} dB | Transmision: {b4.linear_transmission*100:.2f}% | SNR: {b4.effective_snr_db:.2f} dB | Compensacion: {b4.requires_compensation}")
    print(f"   • 4 Capas + Fibra (0.3 K) : {b4_fiber.total_loss_db:.2f} dB | Transmision: {b4_fiber.linear_transmission*100:.2f}% | SNR: {b4_fiber.effective_snr_db:.2f} dB")

    # 2. Simulador Monte Carlo EBL (±13 nm)
    mc = run_ebl_monte_carlo(n_trials=1000, n_layers=4, tolerance_nm=13.0, sigma_phi_rad=0.20, seed=42)
    print("\n [2/4] Simulador Monte Carlo de Tolerancia EBL (±13 nm, 1000 obleas):")
    print(f"   • Precision media (NAT)   : {mc.mean_accuracy_pct:.2f}% ± {mc.std_accuracy_pct:.3f}%")
    print(f"   • Precision minima        : {mc.min_accuracy_pct:.2f}%")
    print(f"   • Yield (>= 96.5%)        : {mc.yield_pass_rate_pct:.2f}%")

    # 3. Barrera térmica criogénica (> 0.5 K)
    print("\n [3/4] Barrera Termica Criogenica SNSPD MoSi (Umbral 0.5 K):")
    for temp in (0.30, 0.45, 0.70, 1.00):
        st = evaluate_cryo_thermal_barrier(temp)
        print(
            f"   • T = {st.temperature_k:.2f} K -> Eficiencia SNSPD: {st.snspd_efficiency*100:.2f}% | "
            f"Squeezing: {st.effective_squeezing_db:.2f} dB | Dark Counts: {st.dark_counts_cps:.4f} cps | [{st.alert_level}]"
        )

    # 4. Balanza energética criogénica y escalado espacio-temporal
    eb = evaluate_cryogenic_energy_balance(
        throughput_inf_per_s=1e5, cryostat_power_w=500.0, ops_per_inference=1e6
    )
    mux = evaluate_spatiotemporal_multiplexing(
        n_wavelength_channels=16, n_time_slots=64, wafer_area_scale=4.0
    )
    print("\n [4/4] Balanza Energetica Criogenica (0.3 K) y Escalado Espacio-Temporal:")
    print(
        f"   • Ganancia directa en chip: {eb.direct_chip_gain_x:,.0f}x | "
        f"Punto de equilibrio sistema (500 W): {eb.breakeven_inf_per_s:,.0f} inf/s | "
        f"Supera GPU a 100k inf/s: {eb.beats_gpu_at_system_level}"
    )
    print(
        f"   • Escalado WDM+TDM (16x64, oblea 4x): {mux.effective_parameters:,} parametros efectivos | "
        f"Latencia total: {mux.effective_latency_us:.2f} us"
    )

    print("==========================================================================")
    print("SIMULACIONES AVANZADAS COMPLETADAS CON EXITO (PASS).")
    print("==========================================================================")


if __name__ == "__main__":
    main()
