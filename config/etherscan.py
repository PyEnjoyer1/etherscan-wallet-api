class EtherscanConfig:
    BASE_URL = "https://api.etherscan.io/v2/api" # Etherscan API v2 url
    
    class Module:
        ACCOUNT = "account"
        TOKEN = "token"

    class Action:
        # Ethereum actions
        BALANCE = "balance"
        TX_LIST = "txlist"
        TX_LIST_INTERNAL = "txlistinternal"

        # Token actions
        TOKENTX = "tokentx"
        TOKENINFO = "tokeninfo"

    class BalanceTag:
        # Tags related to the balance action
        EARLIEST = "earliest"
        PENDING = "pending"
        LATEST = "latest"

    
    class ChainID:
        ETHEREUM_MAINNET = "1"


    class SortOrder:
        ASC = "asc"
        DESC = "desc"


    CURRENCY = "ether"

    STARTBLOCK = 0
    ENDBLOCK = 99999999 

    LIMIT = 10
    PAGE = 1