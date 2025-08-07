from web3 import Web3

from .logger import get_logger
from .truncate import truncate

logger = get_logger(__name__)

class Web3Util:
    """Utility class containing Web3 helper methods."""

    @staticmethod
    def convert_to_checksum_or_raise(address: str):
        """
        Checks if the address is valid. 
        If valid, returns the corresponding checksum address, raises ValueError otherwise.
        """
        if not Web3.is_address(address):
            logger.error(f"Invalid Ethereum address: {truncate(address)}.")
            raise ValueError(f"Invalid Ethereum address: {truncate(address)}.")
        return Web3.to_checksum_address(address)
    
    @staticmethod
    def convert_wei_to_unit(value: int, unit: str):
        """Converts the given wei value to the specified unit value."""
        return Web3.from_wei(value, unit)
    