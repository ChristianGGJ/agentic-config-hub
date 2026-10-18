HUB-TLG-104 está terminado: el linter acepta las subclases de `ArgumentParser` y `validate_repo.py` ya revisa los scripts de cada skill. El comando de aceptación sale con 0.

**1. Resumen.** Arreglé T4 y Q-1.
- **T4:** `script_contract_linter.py` tiene una función nueva, `_parser_class_names`. Resuelve dentro del mismo módulo las clases que derivan de `argparse.ArgumentParser`: con `argparse.X`, con `from argparse import ...` (también con alias), a cualquier nivel de anidación y a través de otra subclase. Una llamada a una de esas clases cuenta como C2. C3 no cambió.
- **Q-1:** `check_script_contract()` en `validate_repo.py` ahora añade todas las carpetas `skills/*/scripts` a la misma ejecución del linter, y el docstring lo dice.
- **Tests:** añadí 6 a `tests/test_script_contract_linter.py` (4 formas que satisfacen C2 y 2 negativas). Cuatro fallan contra el linter anterior.

**2. Archivos escritos**
- `scripts/script_contract_linter.py`: `b14c9f7aa7a432f23c8024a26196e2f907c04e6fb16f3faa1a9a3f7bfce3caf5`
- `scripts/validate_repo.py`: `0eb8dee573ea30c815d6bb7a5c9bd7b91246d92815a052f36445281fe97c5693`
- `tests/test_script_contract_linter.py`: `7aa4e802cdafb6bdc9bd56e43c9ec71b38628821ab7bfadef195ba3da10f0db8`

**3. Comprobaciones**
- `py -B planning/hub-tooling-fixes/checks/HUB-TLG-104.py`: sale con 0, la salida esperada. Las partes A a E dan PASS.
- `py -B -m unittest tests.test_script_contract_linter`: sale con 0, 17 tests (11 antes).
- Linter `--strict` sobre los tres archivos: sale con 0, sin errores ni avisos.
- `validate_repo.py` sale con 1, como estaba previsto: 108 archivos y 97 errores, los mismos que da una ejecución directa del linter.

**4. Aceptación:** A1 a A5, todos PASS.

**5. Desviaciones:** ninguna. No toqué scripts de skills ni nada bajo `planning/`.

**6. Riesgos abiertos**
- Severidad ALTA, responsable `cs-agentic-system-architect`: `validate_repo.py` falla hasta que se resuelvan los 97 hallazgos reales de la sección 8 del manifiesto. Es trabajo del gate 2.
- Severidad BAJA, responsable `cs-tooling-engineer`: la resolución de subclases es por nombre dentro de un módulo. Dos clases con el mismo nombre en ámbitos distintos se tratan como una sola.

**7. Pendiente de orden humana:** nada. No hice ninguna escritura de git.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-104", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "scripts/script_contract_linter.py", "sha256": "b14c9f7aa7a432f23c8024a26196e2f907c04e6fb16f3faa1a9a3f7bfce3caf5"}, {"path": "scripts/validate_repo.py", "sha256": "0eb8dee573ea30c815d6bb7a5c9bd7b91246d92815a052f36445281fe97c5693"}, {"path": "tests/test_script_contract_linter.py", "sha256": "7aa4e802cdafb6bdc9bd56e43c9ec71b38628821ab7bfadef195ba3da10f0db8"}], "checks_run": [{"command": "py -B planning/hub-tooling-fixes/checks/HUB-TLG-104.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B -m unittest tests.test_script_contract_linter", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/script_contract_linter.py scripts/script_contract_linter.py scripts/validate_repo.py tests/test_script_contract_linter.py --strict", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "validate_repo.py exits 1 until the 97 Q-1 findings in skill scripts are resolved (expected, gate-2 work)", "severity": "HIGH", "owner": "cs-agentic-system-architect"}, {"risk": "subclass resolution is by class name within a module; same-named classes in different scopes are conflated", "severity": "LOW", "owner": "cs-tooling-engineer"}], "awaiting_human_order": []}
```