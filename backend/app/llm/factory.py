from app.config import settings
from app.llm.offline import OfflineProvider
from app.llm.nim import NVIDIAProvider

def get_llm_provider():
    if settings.llm_provider.lower() == "nim":
        return NVIDIAProvider(settings.nvidia_api_key, settings.nvidia_base_url, settings.nvidia_model)
    return OfflineProvider()
