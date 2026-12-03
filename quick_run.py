# quick_run.py, saved next to your student_controller/ folder
from martian_greenhouse_sim.simulation import (
    load_student_controller,
    load_student_hardware,
    run_simulation,
)

controller = load_student_controller(search_dirs=["."])
hardware = load_student_hardware(search_dirs=["."])
result = run_simulation(days=30, seed=42, controller_cls=controller, hardware=hardware, log_records=True)
with open("mission_log.csv", "w") as f:
    f.write(result.to_csv())

print(result.summary())

    