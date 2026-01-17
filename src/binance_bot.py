import time
import logging
from binance.spot import Spot
from binance.error import ClientError
from config_loader import ConfigLoader
from strategy import AvellanedaStoikovStrategy

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BinanceHFTBot:
    def __init__(self, config_path="config.yaml"):
        self.loader = ConfigLoader(config_path)
        self.loader.validate_config()
        
        self.exchange_config = self.loader.get_exchange_config()
        self.strategy_config = self.loader.get_strategy_config()
        
        self.symbol = self.exchange_config['symbol']
        self.testnet = self.exchange_config.get('testnet', True)
        
        # Initialize Binance Client
        base_url = "https://testnet.binance.vision" if self.testnet else "https://api.binance.com"
        self.client = Spot(
            api_key=self.exchange_config['api_key'], 
            api_secret=self.exchange_config['api_secret'],
            base_url=base_url
        )
        
        self.strategy = AvellanedaStoikovStrategy(
            gamma=self.strategy_config['gamma'],
            sigma=self.strategy_config['sigma'],
            k=self.strategy_config['k'],
            T=self.strategy_config.get('T', 1.0),
            dt=self.strategy_config.get('dt', 0.005)
        )
        
        self.inventory = 0.0
        self.active_orders = {'bid': None, 'ask': None}

    def get_market_data(self):
        """Fetches current order book ticker."""
        try:
            ticker = self.client.book_ticker(self.symbol)
            best_bid = float(ticker['bidPrice'])
            best_ask = float(ticker['askPrice'])
            mid_price = (best_bid + best_ask) / 2
            return mid_price
        except ClientError as e:
            logger.error(f"Error fetching market data: {e}")
            return None

    def get_position(self):
        """Fetches current asset position."""
        try:
            account = self.client.account()
            balances = account['balances']
            base_asset = self.symbol.replace("USDC", "").replace("USDT", "") # Simple extraction
            # Needed more robust asset extraction for generic pairs, assuming simple structure for now.
            if self.symbol.endswith("USDC"):
              base_asset = self.symbol[:-4]
            elif self.symbol.endswith("USDT"):
              base_asset = self.symbol[:-4]

            for b in balances:
                if b['asset'] == base_asset:
                    return float(b['free']) + float(b['locked'])
            return 0.0
        except ClientError as e:
            logger.error(f"Error fetching position: {e}")
            return 0.0

    def cancel_all_orders(self):
        try:
            self.client.cancel_open_orders(self.symbol)
            self.active_orders = {'bid': None, 'ask': None}
            logger.info("Cancelled all open orders.")
        except ClientError as e:
            logger.error(f"Error cancelling orders: {e}")

    def place_orders(self, bid_price, ask_price):
        """Places bit and ask orders."""
        amount = self.strategy_config['order_amount']
        
        # Format prices to correct precision (Hardcoded 2 decimals for now, should fetch from exchange info)
        bid_price_str = "{:.2f}".format(bid_price)
        ask_price_str = "{:.2f}".format(ask_price)
        
        try:
            # Place Bid
            bid_order = self.client.new_order(
                symbol=self.symbol,
                side="BUY",
                type="LIMIT",
                timeInForce="GTC",
                quantity=amount,
                price=bid_price_str
            )
            self.active_orders['bid'] = bid_order['orderId']
            logger.info(f"Placed BID at {bid_price_str}")

            # Place Ask
            ask_order = self.client.new_order(
                symbol=self.symbol,
                side="SELL",
                type="LIMIT",
                timeInForce="GTC",
                quantity=amount,
                price=ask_price_str
            )
            self.active_orders['ask'] = ask_order['orderId']
            logger.info(f"Placed ASK at {ask_price_str}")

        except ClientError as e:
            logger.error(f"Error placing orders: {e}")

    def run(self):
        logger.info(f"Starting HFT Bot for {self.symbol} on {'Testnet' if self.testnet else 'Mainnet'}")
        
        # Main Loop
        try:
            while True:
                mid_price = self.get_market_data()
                if mid_price is None:
                    time.sleep(1)
                    continue

                # Update Inventory
                # Note: In high frequency this creates Rate Limit issues. 
                # Ideally use User Data Stream (WebSocket) for position updates.
                # For this MVP loop, we check periodically or blindly assume changes.
                # Let's fetch it every iteration implies slow loop.
                self.inventory = self.get_position()
                
                # Check Bounds
                max_inv = self.strategy_config['max_inventory']
                if abs(self.inventory) > max_inv:
                    logger.warning(f"Max inventory reached: {self.inventory}. Pausing or liquidation logic needed.")
                    # Simple logic: Stop placing on the side that increases inventory
                    # For now just continue calculating prices
                
                # Calculate Quotes
                bid, ask, res_price, spread = self.strategy.calculate_quotes(mid_price, self.inventory)
                
                logger.info(f"Mid: {mid_price:.2f} | Res: {res_price:.2f} | Inv: {self.inventory} | Bid: {bid:.2f} | Ask: {ask:.2f}")

                # Simple Cycle: Cancel All -> Place New
                # In real HFT, modify orders or only move if price deviation > threshold
                self.cancel_all_orders()
                self.place_orders(bid, ask)

                time.sleep(self.strategy_config['refresh_interval'])

        except KeyboardInterrupt:
            logger.info("Bot stopped by user.")
            self.cancel_all_orders()

if __name__ == "__main__":
    bot = BinanceHFTBot()
    bot.run()
