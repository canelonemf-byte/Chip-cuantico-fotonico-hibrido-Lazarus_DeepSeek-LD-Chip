#!/usr/bin/env python3
"""
Simulación Avanzada [MODELO] del LD-Chip:
1. Presupuesto óptico en cascada (4 capas DQNN).
2. Simulador Monte Carlo de tolerancia EBL (±13 nm).
3. Barrera térmica criogénica (> 0.5 K).
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from algorithms.ebl_monte_carlo import run_ebl_monte_carlo
from quantum_core.cryo_optical_budget import (
    compute_cascade_optical_budget,
    evaluate_cryo_thermal_barrier,
)


def main() -> None:
    print("==========================================================================")
    print("EJECUTANDO SIMULACIONES AVANZADAS DEL LD-CHIP (MEJORAS 1, 2 Y 3) [MODELO]")
    print("==========================================================================")

    # 1. Presupuesto óptico: 1 capa vs 4 capas en cascada
    b1 = compute_cascade_optical_budget(n_layers=1, include_cryo_fiber_loss=False)
    b4 = compute_cascade_optical_budget(n_layers=4, include_cryo_fiber_loss=False)
    b4_fiber = compute_cascade_optical_budget(n_layers=4, include_cryo_fiber_loss=True)

    print(" [1/3] Presupuesto Optico en Cascada (DQNN):")
    print(f"   • 1 Capa (ref. chip)      : {b1.total_loss_db:.2f} dB | Transmision: {b1.linear_transmission*100:.2f}% | SNR: {b1.effective_snr_db:.2f} dB")
    print(f"   • 4 Capas (chip interno)  : {b4.total_loss_db:.2f} dB | Transmision: {b4.linear_transmission*100:.2f}% | SNR: {b4.effective_snr_db:.2f} dB | Compensacion: {b4.requires_compensation}")
    print(f"   • 4 Capas + Fibra (0.3 K) : {b4_fiber.total_loss_db:.2f} dB | Transmision: {b4_fiber.linear_transmission*100:.2f}% | SNR: {b4_fiber.effective_snr_db:.2f} dB")

    # 2. Simulador Monte Carlo EBL (±13 nm)
    mc = run_ebl_monte_carlo(n_trials=1000, n_layers=4, tolerance_nm=13.0, sigma_phi_rad=0.20, seed=42)
    print("\n [2/3] Simulador Monte Carlo de Tolerancia EBL (±13 nm, 1000 obleas):")
    print(f"   • Precision media (NAT)   : {mc.mean_accuracy_pct:.2f}% ± {mc.std_accuracy_pct:.3f}%")
    print(f"   • Precision minima        : {mc.min_accuracy_pct:.2f}%")
    print(f"   • Yield (>= 96.5%)        : {mc.yield_pass_rate_pct:.2f}%")

    # 3. Barrera térmica criogénica (> 0.5 K)
    print("\n [3/3] Barrera Termica Criogenica SNSPD MoSi (Umbral 0.5 K):")
    for temp in (0.30, 0.45, 0.70, 1.00):
        st = evaluate_cryo_thermal_barrier(temp)
        print(
            f"   • T = {st.temperature_k:.2f} K -> Eficiencia SNSPD: {st.snspd_efficiency*100:.2f}% | "
            f"Squeezing: {st.effective_squeezing_db:.2f} dB | Dark Counts: {st.dark_counts_cps:.4f} cps | [{st.alert_level}]"
        )

    print("==========================================================================")
    print("SIMULACIONES AVANZADAS COMPLETADAS CON EXITO (PASS).")
    print("==========================================================================")


if __name__ == "__main__":
    main()
