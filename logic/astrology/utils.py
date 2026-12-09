from app.kerykeion import KrInstance
from json import loads


def filtrateAndGetDict(user: KrInstance):
    """
    This function is used to filter the data from the KrInstance object.

    Args:
        user (KrInstance): The KrInstance object to be filtered.

    Returns:
        dict: The filtered data.
    """
    data = loads(user.json(dump=False))
    # Kerykeion 3 models this value as Union[int, float]. Pydantic 1 chose
    # the first branch; retain the v3 response type after the framework upgrade.
    data["lunar_phase"]["degrees_between_s_m"] = int(data["lunar_phase"]["degrees_between_s_m"])
    return data
