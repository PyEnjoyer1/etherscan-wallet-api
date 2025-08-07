from config.etherscan import EtherscanConfig

from exceptions import EtherscanDataException

from utils.web3 import Web3Util
from utils.logger import get_logger
from utils.truncate import truncate

from .base_etherscan_service import BaseEtherscanService
from .etherscan_parser import EtherscanResponseParser


logger = get_logger(__name__)


class TokenService(BaseEtherscanService):
    
    async def fetch_token_transactions(self, address: str):
        """Fetch all token transactions for an address."""
        logger.info(f"Fetching token transactions for {truncate(address)}")
        
        params = {
            "module": EtherscanConfig.Module.ACCOUNT,
            "chainid": EtherscanConfig.ChainID.ETHEREUM_MAINNET,
            "action": EtherscanConfig.Action.TOKENTX,
            "address": address,
            "startblock": EtherscanConfig.STARTBLOCK,
            "endblock": EtherscanConfig.ENDBLOCK,
            "page": EtherscanConfig.PAGE,
            "offset": EtherscanConfig.LIMIT,
            "sort": EtherscanConfig.SortOrder.DESC
        }

        data = await self._make_request(params)
        if data is None:
            logger.error(f"No data returned for token transactions: {truncate(address)}")
            raise EtherscanDataException(f"No data returned for token transactions: {truncate(address)}")
        
        token_transactions = EtherscanResponseParser.parse_token_transactions_result(data)
        logger.info(f"Retrieved {len(token_transactions)} token transactions for {truncate(address)}")
        return token_transactions
    
    def process_token_holdings(self, transactions: list, address: str): 
        """Process token transactions to calculate current token holdings."""
        logger.info(f"Processing token holdings for {truncate(address)}")
        
        token_holdings = {}
        skipped_transactions = 0
        processed_transactions = set()

        for transaction in transactions:
            contract_address = transaction.get("contractAddress")
            tx_hash = transaction.get("hash")
            value = transaction.get("value")
            
            if tx_hash in processed_transactions:
                logger.debug(f"Transaction {truncate(tx_hash)} already processed") 
                continue
            processed_transactions.add(tx_hash)

            try:
                value_int = int(value)
            except (ValueError, TypeError):
                logger.debug(f"Invalid value in {truncate(tx_hash)}...: {value}") 
                skipped_transactions += 1
                continue
            
            try:
                from_address = Web3Util.convert_to_checksum_or_raise(transaction.get("from"))
                to_address = Web3Util.convert_to_checksum_or_raise(transaction.get("to"))
            except ValueError as e:
                logger.debug(f"Invalid address in transaction {truncate(tx_hash)}: {e}")  
                skipped_transactions += 1
                continue

            if address not in [from_address, to_address]:
                logger.debug(f"Address {truncate(address)} not in transaction {truncate(tx_hash)}")
                skipped_transactions += 1
                continue

            token_name = transaction.get("tokenName")
            token_symbol = transaction.get("tokenSymbol")
            token_decimal = transaction.get("tokenDecimal")

            if contract_address not in token_holdings:
                token_holdings[contract_address] = {
                    "balance": 0,
                    "name": token_name,
                    "symbol": token_symbol,
                    "decimals": token_decimal
                }

            if from_address == address:
                token_holdings[contract_address]["balance"] -= value_int
            elif to_address == address:
                token_holdings[contract_address]["balance"] += value_int
        

        if skipped_transactions:
            logger.info(f"Skipped {skipped_transactions} invalid transactions.")
               
        logger.info(f"Processed {len(token_holdings)} unique tokens for {truncate(address)}.")
        return token_holdings
    
    async def fetch_token_holdings(self, address: str):
        token_transactions = await self.fetch_token_transactions(address)
        return self.process_token_holdings(token_transactions, address)