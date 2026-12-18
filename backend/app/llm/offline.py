from app.llm.provider import LLMProvider

class OfflineProvider(LLMProvider):
    """Deterministic local reasoning; no network or API key required."""
    async def generate(self, system_prompt: str, user_prompt: str) -> str:
        text = user_prompt.lower()
        if "bearing" in text or "vibration" in text:
            return ("Bearing wear is the leading hypothesis: vibration is elevated and may accelerate "
                    "mechanical fatigue. Recommend a controlled inspection, lubrication check and "
                    "bearing replacement during the next safe maintenance window.")
        if "overheat" in text or "temperature" in text:
            return ("Thermal stress is above the operating envelope. Reduce load, verify cooling flow, "
                    "inspect lubrication and schedule a thermal inspection before resuming full throughput.")
        return ("Use a controlled inspection and corrective maintenance workflow. Preserve production "
                "safety, verify the machine state after intervention and document the outcome.")
