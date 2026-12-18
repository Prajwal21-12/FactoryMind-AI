from app.simulator.factory import FactorySimulator

def test_factory_has_twelve_machines_and_fault_injection():
    sim=FactorySimulator(42)
    assert len(sim.machines)==12
    sim.inject_fault("CNC-01","bearing_wear")
    rows=sim.tick()
    cnc=next(x for x in rows if x["machine_id"]=="CNC-01")
    assert cnc["vibration"] > 1.2
