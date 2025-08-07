from utils.web3 import Web3Util
from utils.truncate import truncate
from utils.logger import get_logger
from config.etherscan import EtherscanConfig

from .base_etherscan_service import BaseEtherscanService
from .etherscan_parser import EtherscanResponseParser

from exceptions import EtherscanDataException


logger = get_logger(__name__)

  
class EthereumService(BaseEtherscanService):

    def _build_common_params(self, address: str):
        """Returns a dictionary of common/shared paramaters."""
        return {
            "module": EtherscanConfig.Module.ACCOUNT,
            "chainid": EtherscanConfig.ChainID.ETHEREUM_MAINNET,
            "address": address
        }

    async def fetch_balance(self, address: str, currency: str):
        logger.info(f"Fetching balance for: {truncate(address)}")
        params = {
            **self._build_common_params(address),
            "action": EtherscanConfig.Action.BALANCE,
            "tag": EtherscanConfig.BalanceTag.LATEST
        }

        data = await self._make_request(params=params)
        if data is None:
            logger.error(f"No balance data retrieved for: {truncate(address)}")
            raise EtherscanDataException(
                f"No data returned for balance request: {truncate(address)}"
                )

        logger.info(f"Retrieved balance for: {truncate(address)}")
        wei_value = EtherscanResponseParser.parse_balance_result(data)
        return Web3Util.convert_wei_to_unit(wei_value, currency)

    async def fetch_transactions(self, address: str, action: str):
        logger.info(f"Fetching transactions for: {truncate(address)}")
        params = {
            **self._build_common_params(address),
            "action": action,
            "startblock": EtherscanConfig.STARTBLOCK,
            "endblock": EtherscanConfig.ENDBLOCK,
            "page": EtherscanConfig.PAGE,
            "offset": EtherscanConfig.LIMIT,
            "sort": EtherscanConfig.SortOrder.DESC
        }

        data = await self._make_request(params=params)
        if data is None:
            logger.error(f"No transaction data retrieved for: {truncate(address)}")
            raise EtherscanDataException(
                f"No data returned for transaction request: {truncate(address)}"
                )
    
        transactions = EtherscanResponseParser.parse_transactions_result(data)
        return transactions




