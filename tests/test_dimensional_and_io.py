"""Pruebas unitarias de coherencia dimensional, E/S y auditoría del repositorio [MODELO]."""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from algorithms.ebl_monte_carlo import run_ebl_monte_carlo
from algorithms.hybrid_optimizer import hybrid_cost_with_log_reg, optimize_variational_step
from bots.repo_auditor import run_audit
from chem_bio_meta.coupled_models import logarithmic_transduction, reaction_diffusion_step
from quantum_core.ansatz_hamiltonian import (
    complex_permittivity,
    expectation_hamiltonian,
    squeezing_variance_ratio,
)
from quantum_core.cryo_energy_and_scaling import (
    evaluate_cryogenic_energy_balance,
    evaluate_spatiotemporal_multiplexing,
)
from quantum_core.cryo_optical_budget import (
    compute_cascade_optical_budget,
    evaluate_cryo_thermal_barrier,
)


class TestDimensionalAndIO(unittest.TestCase):
    def test_repo_audit_passes(self) -> None:
        verdict, report = run_audit(ROOT)
        self.assertEqual(verdict, "PASS", f"Auditoría fallida: {report}")

    def test_quantum_core_models(self) -> None:
        theta = np.array([0.0, math.pi / 2, math.pi])
        couplings = np.array([1.0, 1.0, 1.0])
        self.assertAlmostEqual(expectation_hamiltonian(theta, couplings), 0.0, places=12)

        ratio = squeezing_variance_ratio(6.1)
        self.assertTrue(0.0 < ratio < 1.0)

        eps = complex_permittivity(omega=2.0, eps_inf=1.0, omega_p=1.0, gamma=0.05)
        self.assertIsInstance(eps, complex)
        self.assertGreater(eps.imag, 0.0)

    def test_chem_bio_models_and_si_guards(self) -> None:
        self.assertEqual(logarithmic_transduction(0.0, 1.0), 0.0)
        self.assertAlmostEqual(logarithmic_transduction(9.0, 1.0), 1.0, places=12)

        c_next = reaction_diffusion_step(
            c_center=1.0,
            c_neighbors_mean=2.0,
            diffusivity=1e-9,
            dx=1e-6,
            dt=1e-4,
            reaction_rate=0.0,
        )
        self.assertGreater(c_next, 1.0)

        with self.assertRaises(ValueError):
            logarithmic_transduction(-1.0, 1.0)

    def test_hybrid_optimizer_decreases_cost(self) -> None:
        theta = np.array([0.8, -0.6])
        couplings = np.array([1.0, 1.0])
        c0 = hybrid_cost_with_log_reg(
            expectation_hamiltonian(theta, couplings), theta, lambda_log=0.01
        )
        theta_next = optimize_variational_step(theta, couplings, lr=0.1, lambda_log=0.01)
        c1 = hybrid_cost_with_log_reg(
            expectation_hamiltonian(theta_next, couplings), theta_next, lambda_log=0.01
        )
        self.assertLess(c1, c0)

    def test_cascade_optical_budget_4_layers(self) -> None:
        b1 = compute_cascade_optical_budget(n_layers=1, include_cryo_fiber_loss=False)
        self.assertAlmostEqual(b1.total_loss_db, -3.55, places=2)
        self.assertAlmostEqual(b1.linear_transmission, 0.44157, places=3)

        b4 = compute_cascade_optical_budget(n_layers=4, include_cryo_fiber_loss=False)
        self.assertAlmostEqual(b4.total_loss_db, -6.25, places=2)
        self.assertTrue(b4.requires_compensation)
        self.assertGreater(b4.effective_snr_db, 130.0)

        with self.assertRaises(ValueError):
            compute_cascade_optical_budget(n_layers=0)

    def test_cryo_thermal_barrier_above_half_kelvin(self) -> None:
        nominal = evaluate_cryo_thermal_barrier(0.30)
        self.assertEqual(nominal.alert_level, "NOMINAL")
        self.assertAlmostEqual(nominal.snspd_efficiency, 0.987, places=3)

        critical = evaluate_cryo_thermal_barrier(0.85)
        self.assertEqual(critical.alert_level, "CRITICO_BARRERA_TERMICA")
        self.assertLess(critical.snspd_efficiency, nominal.snspd_efficiency)
        self.assertLess(critical.effective_squeezing_db, nominal.effective_squeezing_db)
        self.assertGreater(critical.dark_counts_cps, nominal.dark_counts_cps)

        with self.assertRaises(ValueError):
            evaluate_cryo_thermal_barrier(0.0)

    def test_ebl_monte_carlo_yield(self) -> None:
        res = run_ebl_monte_carlo(n_trials=500, n_layers=4, tolerance_nm=13.0, seed=42)
        self.assertEqual(res.n_trials, 500)
        self.assertGreater(res.mean_accuracy_pct, 96.5)
        self.assertGreater(res.yield_pass_rate_pct, 80.0)

        with self.assertRaises(ValueError):
            run_ebl_monte_carlo(n_trials=0)

    def test_cryo_energy_balance_and_multiplexing(self) -> None:
        low_rate = evaluate_cryogenic_energy_balance(
            throughput_inf_per_s=1e6, cryostat_power_w=500.0, ops_per_inference=1e6
        )
        self.assertAlmostEqual(low_rate.direct_chip_gain_x, 83333.33, places=1)
        self.assertGreater(low_rate.breakeven_inf_per_s, 0.0)

        mux = evaluate_spatiotemporal_multiplexing(
            n_wavelength_channels=16, n_time_slots=64, wafer_area_scale=4.0
        )
        self.assertEqual(mux.effective_parameters, 3136 * 4 * 16 * 64)
        self.assertAlmostEqual(mux.effective_latency_us, 0.410 * 64, places=3)

        with self.assertRaises(ValueError):
            evaluate_cryogenic_energy_balance(throughput_inf_per_s=0.0)


if __name__ == "__main__":
    unittest.main()
