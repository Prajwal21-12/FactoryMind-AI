from app.simulator.factory import FactorySimulator

class FaultInjector:
    def __init__(self, simulator: FactorySimulator):
        self.simulator = simulator

    def inject(self, machine_id: str, fault_type: str) -> dict:
        return self.simulator.inject_fault(machine_id, fault_type)

    def random_chaos(self) -> dict:
        return self.simulator.random_chaos()

    def reset(self) -> None:
        self.simulator.reset()
