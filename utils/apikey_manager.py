import asyncio
import itertools

from .logger import get_logger
from .truncate import truncate


logger = get_logger(__name__)


class ApiKeyManager:
    """Class for managing API key rotation and avoidance of hitting the possible rate limits."""
    def __init__(self, keys):
        if not keys:
            logger.error(f"No API keys provided upon initialization of {self.__class__.__name__}")
            raise ValueError(
                f"No API keys provided upon initialization of {self.__class__.__name__}"
                )
        self.keys = keys
        self.key_cycle = itertools.cycle(self.keys)
        self.lock = asyncio.Lock()
        self.sleep_time = 0.1 # Sleep time to avoid hitting possible rate limits

    async def get_next_key(self):
        """Returns the next key in rotation ensuring no rate limit is exceeded."""
        async with self.lock:
            await asyncio.sleep(self.sleep_time)
            key = next(self.key_cycle)
            logger.debug(f"Currently using Etherscan API key: {truncate(key)}")
            return key







        
