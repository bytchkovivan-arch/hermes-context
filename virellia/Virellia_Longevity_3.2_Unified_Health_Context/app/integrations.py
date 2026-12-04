from typing import Protocol, Any

class HealthSource(Protocol):
    """Common contract for wearable and health-app connectors."""
    source_name: str
    async def fetch_metrics(self, user_id: str, since: str | None = None) -> list[dict[str, Any]]: ...

class GarminConnector:
    source_name = "garmin"
    async def fetch_metrics(self, user_id: str, since: str | None = None):
        # Placeholder: implement only through an authorized supported API/export.
        return []

class AppleHealthConnector:
    source_name = "apple_health"
    # HealthKit data is typically read by the iOS app with user permission
    # and securely synced to the LifeLog backend.
    async def fetch_metrics(self, user_id: str, since: str | None = None):
        return []

class HealthConnectConnector:
    source_name = "health_connect"
    # Android Health Connect integration is implemented in the mobile layer.
    async def fetch_metrics(self, user_id: str, since: str | None = None):
        return []
