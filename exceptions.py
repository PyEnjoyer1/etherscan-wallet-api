"""Module containing custom exceptions."""

class EtherscanException(Exception):
    """Base exception for Etherscan-related errors"""
    pass


class EtherscanAPIException(EtherscanException):
    """API request/response errors (network, rate limits, invalid responses)"""
    pass

 
class EtherscanDataException(EtherscanException):
    """Data validation or parsing errors"""
    pass