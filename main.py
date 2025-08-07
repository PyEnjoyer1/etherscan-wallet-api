import httpx
from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager

from exceptions import EtherscanAPIException, EtherscanDataException

from services.wallet_service import WalletService

from utils.logger import get_logger


from decouple import config


logger = get_logger(__name__)



def create_api_keys():
    """Create and filter API keys from environment."""
    return [
        key for key in [
            config("ETHERSCAN_APIKEY_1", default=None),
            config("ETHERSCAN_APIKEY_2", default=None),
            config("ETHERSCAN_APIKEY_3", default=None)
        ] if key is not None # Filter out None values
    ]

async def create_wallet_service():
    """Create HTTP client and wallet service."""
    client = httpx.AsyncClient()
    api_keys = create_api_keys()
    wallet_service = WalletService(client, api_keys)
    logger.info(
        f"Created {client.__class__.__name__} client and {wallet_service.__class__.__name__} service."
        )
    return client, wallet_service

async def cleanup_client(client: httpx.AsyncClient):
    """Close HTTP client."""
    await client.aclose()
    logger.info(f"{client.__class__.__name__} client closed.")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up the application...")
    client, wallet_service = await create_wallet_service()
    
    app.state.client = client
    app.state.wallet_service = wallet_service

    yield

    logger.info("Shutting down the application...")
    await cleanup_client(client)


app = FastAPI(lifespan=lifespan)


@app.get("/wallet/{address}")
async def wallet_overview(address: str):
    """
    Get complete wallet overview including ETH balance and token holdings.
    """
    try:
        data = await app.state.wallet_service.fetch_wallet_overview(address)
    except ValueError as e:
        logger.error(e)
        raise HTTPException(status_code=400, detail=f"Invalid address: {e}")
    except EtherscanDataException as e:
        logger.error(e)
        raise HTTPException(status_code=502, detail=f"Upstream data error: {e}")
    except EtherscanAPIException as e:
        logger.error(e)
        raise HTTPException(status_code=503, detail=f"Upstream API unavailable: {e}")
    except httpx.HTTPError as e:
        raise HTTPException(status_code=502, detail="Network error contacting upstream API")
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")

    return {"data": data}
