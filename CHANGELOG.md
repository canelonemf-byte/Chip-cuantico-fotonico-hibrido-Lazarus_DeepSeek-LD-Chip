# Changelog — Proyecto LD-Chip

Todos los cambios relevantes del repositorio del **Chip Cuántico Fotónico Híbrido Lázaro–DeepSeek (LD-Chip)** se documentan en este archivo.

## [v3.0.0] - 2026-12-21

### Añadido
- **Presupuesto óptico de 4 capas en cascada y barrera térmica (`src/quantum_core/cryo_optical_budget.py`):** modelado completo de la atenuación acumulada (1 capa `-3.55 dB` / 44.16% vs. 4 capas `-6.25 dB` / `-7.01 dB` con fibra criogénica) y degradación SNSPD MoSi / PPLN por encima de `0.5 K`.
- **Simulador Monte Carlo EBL (`src/algorithms/ebl_monte_carlo.py`):** validación de resiliencia litográfica (`±13 nm`, `1000` obleas simuladas) con entrenamiento consciente del ruido (NAT).
- **Balanza energética criogénica y escalado (`src/quantum_core/cryo_energy_and_scaling.py`):** evaluación del punto de equilibrio entre inferencia pasiva (`1.2e-16 J/op`) y consumo continuo del criostato de Helio-3 (`0.3 K`), más modelado de multiplexación espacio-temporal.
- **Suite de simulaciones avanzadas (`artifacts_ld_chip/simulations/test_advanced_enhancements.py`)** integrada en las pruebas unitarias (`tests/test_dimensional_and_io.py`).
- **Verificación multiplataforma:** script `scripts/verify_windows11.ps1` (UTF-8 BOM) y flujo CI en `.github/workflows/ci.yml` para Ubuntu y Windows.

### Estado de Evidencia
- Diseño teórico, código de modelado, pruebas unitarias y simulaciones: **Completado (Nivel E3 / Nivel 4 FDTD)**.
- Fabricación física en sala limpia y medición en criostato real a `0.3 K`: **Pendiente de validación experimental en laboratorio**.
