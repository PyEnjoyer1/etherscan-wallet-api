# Crypto Wallet API

An async API for checking Ethereum wallet balances and token holdings. I built this to learn FastAPI and async programming while working with real blockchain data.

## What it does

Give it an Ethereum address and it returns:
- ETH balance 
- Transactions lists (both normal and internal)
- Token holdings (calculated from transaction history)
- Properly formatted JSON response

The API looks at all token transactions for an address and figures out current balances by adding up the ins and outs.

## Tech Stack

- **FastAPI** - async web framework
- **httpx** - async HTTP client for external API calls
- **Etherscan API** - blockchain data source
- **Custom rate limiting** - rotating through multiple API keys to avoid limits

## Features

- Async/await throughout (no blocking requests)
- API key rotation to avoid rate limits 
- Calculates token balances from transaction history
- Proper error handling with HTTP status codes
- Address validation to prevent mistakes

## API Endpoints

### `GET /wallet/{address}`

Returns complete wallet overview including ETH balance and token holdings.

**Example:**
```bash
curl "http://localhost:8000/wallet/0x742d35Cc6634C0532925a3b8D7389C0A4B5c8827"
```

**Response:**
```json
{
  "data": {
    "address": "0x742d35Cc6634C0532925a3b8D7389C0A4B5c8827",
    "eth_balance": "1.234",
    "transactions": {
      "normal": [
        {
          "hash": "0x123...",
          "from": "0xabc...",
          "to": "0xdef...",
          "value": "0.5",
          "timestamp": "2025-08-07T12:34:56"
        }
      ],
      "internal": [
        {
          "hash": "0x456...",
          "from": "0xaaa...",
          "to": "0xbbb...",
          "value": "0.05",
          "timestamp": "2025-08-07T12:34:59"
        }
      ]
    },
    "token_holdings": {
      "0xA0b86a33E6441f0C9C58E449D87b6d000000": {
        "balance": 1000000,
        "name": "Tether USD",
        "symbol": "USDT",
        "decimals": "6"
      }
    }
  }
}

```

## Quick Start

1. **Clone the repo**
```bash
git clone https://github.com/PyEnjoyer1/etherscan-wallet-api.git
cd etherscan-wallet-api
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**
```bash
cp .env.example .env
```

4. **Run the API**
```bash
uvicorn main:app --reload
```

5. **Check it out**
- API: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

## Environment Variables

You'll need at least one Etherscan API key (get them free at etherscan.io):

```env
ETHERSCAN_APIKEY_1=your_first_api_key_here
ETHERSCAN_APIKEY_2=your_second_api_key_here  # optional but recommended
ETHERSCAN_APIKEY_3=your_third_api_key_here   # optional but recommended
```

Multiple keys are recommended as the API automatically rotates between them to avoid rate limits.

## How it works

The API rotates between multiple Etherscan API keys to avoid hitting rate limits. For token balances, instead of just calling a balance endpoint, it fetches all token transactions and calculates the current balance by processing each transaction.

## Why I built this

I wanted to practice with FastAPI and async programming, and I was curious about how crypto wallets actually work behind the scenes.

## What I learned

- How to use FastAPI with proper startup/shutdown lifecycle
- Async programming patterns and when you need locks
- Working with external APIs and handling their limitations  
- Basic Ethereum/token concepts
- Error handling that actually makes sense

