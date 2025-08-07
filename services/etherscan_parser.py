from exceptions import EtherscanDataException

from utils.logger import get_logger


logger = get_logger(__name__)


class EtherscanResponseParser:

    @staticmethod
    def _unpack_response_data(data: dict):
        if not isinstance(data, dict):
            logger.warning(f"Invalid response format: {type(data)} - {data}")
            raise EtherscanDataException("Invalid response format. Expected dict.")
        return data.get("status"), data.get("message"), data.get("result")

    @staticmethod
    def parse_balance_result(data: dict):
        status, message, result = EtherscanResponseParser._unpack_response_data(data)
        if status == "0" or message == "NOTOK":
            logger.warning(f"Etherscan API error: {status} - {message} - {result}")
            raise EtherscanDataException(f"Error: {result}. Message: {message}.")
        
        try:
            return int(result) if result else 0
        except (ValueError, TypeError):
            logger.warning(f"Failed to convert balance result: {result}")
            raise EtherscanDataException(f"Invalid balance data returned: {result}.")
        

    @staticmethod
    def _parse_list_result(data: dict, invalid_response_error_msg: str):
        status, message, result = EtherscanResponseParser._unpack_response_data(data)
        if status == "0" and message not in ["No transactions found", "OK"]:
            logger.warning(f"Etherscan API error: {status} - {message} - {result}")
            raise EtherscanDataException(f"Error: {result}. Message: {message}.")
        
        if not result:
            logger.info("No transactions retrieved.")
            return []
        
        if not isinstance(result, list):
            logger.warning(f"Invalid response format: {type(result)} - {result}")
            raise EtherscanDataException(invalid_response_error_msg)
        
        return result

    @staticmethod 
    def parse_transactions_result(data: dict):
        return EtherscanResponseParser._parse_list_result(
            data, 
            "Failed to retrieve transactions."
            )

    @staticmethod
    def parse_token_transactions_result(data: dict):
        return EtherscanResponseParser._parse_list_result(
            data,
            "Failed to retrieve token transactions."
        )
        