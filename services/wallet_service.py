import asyncio
import httpx

from typing import cast

from config.etherscan import EtherscanConfig
from config.constants import (
    get_default_fallback_balance, 
    get_default_fallback_tx, 
    get_default_fallback_token_holdings
    )
from utils.web3 import Web3Util
from utils.apikey_manager import ApiKeyManager
from utils.logger import get_logger
from utils.truncate import truncate

from .ethereum_service import EthereumService
from .token_service import TokenService



logger = get_logger(__name__)


class WalletService:

    def __init__(self, client: httpx.AsyncClient, api_keys: list):
        if not api_keys:
            logger.error("No Etherscan API keys provided.")
            raise ValueError("At least one Etherscan API key must be provided.")
        self.api_key_manager = ApiKeyManager(api_keys)
        self.ethereum_service = EthereumService(client, self.api_key_manager)
        self.token_service = TokenService(client, self.api_key_manager)
        logger.info(f"Initializing {self.__class__.__name__}.")

    async def fetch_wallet_overview(self, address: str):
        checksum_address = Web3Util.convert_to_checksum_or_raise(address)
        
        logger.info(f"Fetching wallet data for: {truncate(address)}")

        balance, tx, tx_internal, token_holdings = await asyncio.gather(
            self.ethereum_service.fetch_balance(checksum_address, EtherscanConfig.CURRENCY),
            self.ethereum_service.fetch_transactions(
                checksum_address, 
                EtherscanConfig.Action.TX_LIST),
            self.ethereum_service.fetch_transactions(
                checksum_address, 
                EtherscanConfig.Action.TX_LIST_INTERNAL
                ),
            self.token_service.fetch_token_holdings(checksum_address),
            return_exceptions=True
        )

        balance_safe = self._handle_partial_failure(
            balance, 
            get_default_fallback_balance(),
            self.ethereum_service.fetch_balance
            )
        tx_safe = self._handle_partial_failure(
            tx, 
            get_default_fallback_tx(),
            self.ethereum_service.fetch_transactions
            )
        tx_internal_safe = self._handle_partial_failure(
            tx_internal, 
            get_default_fallback_tx(),
            self.ethereum_service.fetch_transactions
            )
        token_holdings_safe = self._handle_partial_failure(
            token_holdings, 
            get_default_fallback_token_holdings(),
            self.token_service.fetch_token_holdings
            )

        return {
            "address": checksum_address,
            "eth_balance": balance_safe,
            "transactions": {
                "normal": tx_safe,
                "internal": tx_internal_safe,
            },
            "tokens": token_holdings_safe,
            "summary": {
                "total_transactions": len(cast(list, tx_safe)) + len(cast(list, tx_internal_safe)),
                "token_count": len(cast(dict, token_holdings_safe))
            }
        }

    def _handle_partial_failure(self, result, default_val, method=None):
        """Helper method to gracefully handle possible partial failures from asyncio.gather() calls."""
        if not isinstance(result, Exception):
            return result
        
        method_name = getattr(method, "__name__", "unknown")
        logger.warning(f"Partial failure while performing \"{method_name}\": {result}.")
        return default_val