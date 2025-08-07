import asyncio
import httpx

from config.etherscan import EtherscanConfig
from utils.apikey_manager import ApiKeyManager
from utils.logger import get_logger
from exceptions import EtherscanAPIException, EtherscanDataException

from fibonacci import fibonacci


logger = get_logger(__name__)


class BaseEtherscanService:
    """
    Base class for handling the client, Etherscan API key rotation and requests to
    the Etherscan API.
    """
    def __init__(self, client: httpx.AsyncClient, api_key_manager: ApiKeyManager):
       self.client = client
       self.api_key_manager = api_key_manager
       logger.info(f"Successfully initialized {self.__class__.__name__} service.")

    async def _make_request(self, params: dict, max_attempts=5):
        request_info = self._get_request_info(params)

        logger.info(
            f"Making Etherscan API request: {request_info}"
            )

        backoff_delays = fibonacci(1, max_attempts + 1) 

        for attempt in range(max_attempts):
            api_key = await self.api_key_manager.get_next_key()
            params["apikey"] = api_key
           
            try:
                response = await self.client.get(EtherscanConfig.BASE_URL, params=params)
                response.raise_for_status()
                logger.info(f"Etherscan API request successful: {request_info}.")

                try:
                    return response.json()
                except ValueError as e:
                    error_msg = f"Malformed json response from Etherscan request: {request_info} - {e}"
                    logger.debug(f"{error_msg}. Params: {params}, Response: {response}")
                    raise EtherscanDataException(error_msg)
                
            except httpx.HTTPError as e:
                if attempt == max_attempts - 1: # Last attempt
                    logger.error(
                        f"Etherscan API request failed after {max_attempts}: {request_info} - {e}."
                        )
                    raise EtherscanAPIException(f"API error after {max_attempts} attempts: {e}.")
                logger.warning(
                    f"Etherscan API request failed ({attempt + 1}/{max_attempts}) - {request_info} - {e}."
                    )
                await asyncio.sleep(backoff_delays[attempt]) # Fibonacci-based backoff
            
        
    def _get_request_info(self, params: dict):
        return f"{params.get('module', 'unknown_module')}.{params.get('action', 'unknown_action')}"
        
        

