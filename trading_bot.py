from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException
import logging
from datetime import datetime
from typing import Dict, Optional, Literal
import json
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'trading_bot_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class BasicBot:
    """
    A basic trading bot for Binance Futures Testnet
    Supports market, limit, and stop-limit orders
    """
    
    def __init__(self, api_key: str, api_secret: str, testnet: bool = True):
        """
        Initialize the trading bot
        
        Args:
            api_key: Binance API key
            api_secret: Binance API secret
            testnet: Whether to use testnet (default: True)
        """
        try:
            self.client = Client(api_key, api_secret, testnet=testnet)
            if testnet:
                self.client.API_URL = 'https://testnet.binancefuture.com'
            
            logger.info("Bot initialized successfully")
            logger.info(f"Using {'TESTNET' if testnet else 'MAINNET'}")
            
            # Test connection
            self._test_connection()
            
        except Exception as e:
            logger.error(f"Failed to initialize bot: {str(e)}")
            raise
    
    def _test_connection(self):
        """Test API connection and log account information"""
        try:
            account_info = self.client.futures_account()
            logger.info("Connection successful!")
            logger.info(f"Account balance: {account_info.get('totalWalletBalance', 'N/A')} USDT")
        except BinanceAPIException as e:
            logger.error(f"API connection failed: {e.message}")
            raise
    
    def _validate_order_params(self, symbol: str, side: str, order_type: str, 
                               quantity: float, price: Optional[float] = None,
                               stop_price: Optional[float] = None) -> bool:
        """
        Validate order parameters
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            order_type: 'MARKET', 'LIMIT', or 'STOP_LIMIT'
            quantity: Order quantity
            price: Limit price (required for LIMIT and STOP_LIMIT)
            stop_price: Stop price (required for STOP_LIMIT)
        
        Returns:
            bool: True if valid, raises ValueError otherwise
        """
        if not symbol or not isinstance(symbol, str):
            raise ValueError("Invalid symbol")
        
        if side not in ['BUY', 'SELL']:
            raise ValueError("Side must be 'BUY' or 'SELL'")
        
        if order_type not in ['MARKET', 'LIMIT', 'STOP_LIMIT']:
            raise ValueError("Order type must be 'MARKET', 'LIMIT', or 'STOP_LIMIT'")
        
        if quantity <= 0:
            raise ValueError("Quantity must be greater than 0")
        
        if order_type in ['LIMIT', 'STOP_LIMIT'] and (not price or price <= 0):
            raise ValueError(f"{order_type} order requires a valid price")
        
        if order_type == 'STOP_LIMIT' and (not stop_price or stop_price <= 0):
            raise ValueError("STOP_LIMIT order requires a valid stop price")
        
        return True
    
    def place_market_order(self, symbol: str, side: str, quantity: float) -> Dict:
        """
        Place a market order
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            quantity: Order quantity
        
        Returns:
            Dict: Order response from Binance
        """
        try:
            self._validate_order_params(symbol, side, 'MARKET', quantity)
            
            logger.info(f"Placing MARKET {side} order: {quantity} {symbol}")
            
            order = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='MARKET',
                quantity=quantity
            )
            
            logger.info(f"Order placed successfully! Order ID: {order['orderId']}")
            logger.info(f"Order details: {json.dumps(order, indent=2)}")
            
            return order
            
        except BinanceAPIException as e:
            logger.error(f"Binance API error: {e.message}")
            raise
        except BinanceOrderException as e:
            logger.error(f"Order error: {e.message}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            raise
    
    def place_limit_order(self, symbol: str, side: str, quantity: float, 
                         price: float, time_in_force: str = 'GTC') -> Dict:
        """
        Place a limit order
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            quantity: Order quantity
            price: Limit price
            time_in_force: Time in force (default: 'GTC' - Good Till Cancel)
        
        Returns:
            Dict: Order response from Binance
        """
        try:
            self._validate_order_params(symbol, side, 'LIMIT', quantity, price)
            
            logger.info(f"Placing LIMIT {side} order: {quantity} {symbol} @ {price}")
            
            order = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='LIMIT',
                quantity=quantity,
                price=price,
                timeInForce=time_in_force
            )
            
            logger.info(f"Order placed successfully! Order ID: {order['orderId']}")
            logger.info(f"Order details: {json.dumps(order, indent=2)}")
            
            return order
            
        except BinanceAPIException as e:
            logger.error(f"Binance API error: {e.message}")
            raise
        except BinanceOrderException as e:
            logger.error(f"Order error: {e.message}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            raise
    
    def place_stop_limit_order(self, symbol: str, side: str, quantity: float,
                              price: float, stop_price: float, 
                              time_in_force: str = 'GTC') -> Dict:
        """
        Place a stop-limit order (BONUS feature)
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            quantity: Order quantity
            price: Limit price
            stop_price: Stop trigger price
            time_in_force: Time in force (default: 'GTC')
        
        Returns:
            Dict: Order response from Binance
        """
        try:
            self._validate_order_params(symbol, side, 'STOP_LIMIT', quantity, price, stop_price)
            
            logger.info(f"Placing STOP_LIMIT {side} order: {quantity} {symbol} @ {price}, Stop: {stop_price}")
            
            order = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='STOP',
                quantity=quantity,
                price=price,
                stopPrice=stop_price,
                timeInForce=time_in_force
            )
            
            logger.info(f"Order placed successfully! Order ID: {order['orderId']}")
            logger.info(f"Order details: {json.dumps(order, indent=2)}")
            
            return order
            
        except BinanceAPIException as e:
            logger.error(f"Binance API error: {e.message}")
            raise
        except BinanceOrderException as e:
            logger.error(f"Order error: {e.message}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            raise
    
    def get_order_status(self, symbol: str, order_id: int) -> Dict:
        """
        Get order status
        
        Args:
            symbol: Trading pair
            order_id: Order ID
        
        Returns:
            Dict: Order status information
        """
        try:
            order = self.client.futures_get_order(symbol=symbol, orderId=order_id)
            logger.info(f"Order {order_id} status: {order['status']}")
            return order
        except Exception as e:
            logger.error(f"Failed to get order status: {str(e)}")
            raise
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict:
        """
        Cancel an open order
        
        Args:
            symbol: Trading pair
            order_id: Order ID
        
        Returns:
            Dict: Cancellation response
        """
        try:
            result = self.client.futures_cancel_order(symbol=symbol, orderId=order_id)
            logger.info(f"Order {order_id} cancelled successfully")
            return result
        except Exception as e:
            logger.error(f"Failed to cancel order: {str(e)}")
            raise
    
    def get_account_balance(self) -> Dict:
        """Get account balance"""
        try:
            account = self.client.futures_account()
            logger.info("Account balance retrieved")
            return account
        except Exception as e:
            logger.error(f"Failed to get account balance: {str(e)}")
            raise
    
    def get_open_orders(self, symbol: Optional[str] = None) -> list:
        """
        Get all open orders
        
        Args:
            symbol: Optional trading pair filter
        
        Returns:
            list: List of open orders
        """
        try:
            if symbol:
                orders = self.client.futures_get_open_orders(symbol=symbol)
            else:
                orders = self.client.futures_get_open_orders()
            logger.info(f"Retrieved {len(orders)} open orders")
            return orders
        except Exception as e:
            logger.error(f"Failed to get open orders: {str(e)}")
            raise


def display_menu():
    """Display CLI menu"""
    print("\n" + "="*60)
    print("BINANCE FUTURES TRADING BOT - TESTNET")
    print("="*60)
    print("1. Place Market Order")
    print("2. Place Limit Order")
    print("3. Place Stop-Limit Order (BONUS)")
    print("4. Check Order Status")
    print("5. View Open Orders")
    print("6. Cancel Order")
    print("7. View Account Balance")
    print("8. Exit")
    print("="*60)


def get_user_input(prompt: str, input_type=str, validator=None):
    """Get and validate user input"""
    while True:
        try:
            value = input(prompt)
            if input_type != str:
                value = input_type(value)
            if validator and not validator(value):
                print("Invalid input. Please try again.")
                continue
            return value
        except ValueError:
            print(f"Invalid input. Expected {input_type.__name__}.")
        except KeyboardInterrupt:
            print("\nOperation cancelled.")
            return None


def main():
    """Main CLI interface"""
    print("\nWelcome to Binance Futures Trading Bot!")
    print("Please enter your API credentials:")
    
    api_key = input("API Key: ").strip()
    api_secret = input("API Secret: ").strip()
    
    if not api_key or not api_secret:
        print("Error: API credentials are required!")
        return
    
    try:
        bot = BasicBot(api_key, api_secret, testnet=True)
        print("\n✓ Bot initialized successfully!")
        
        while True:
            display_menu()
            choice = get_user_input("\nEnter your choice (1-8): ", int)
            
            if choice is None:
                continue
            
            if choice == 1:  # Market Order
                print("\n--- MARKET ORDER ---")
                symbol = get_user_input("Symbol (e.g., BTCUSDT): ", str).upper()
                side = get_user_input("Side (BUY/SELL): ", str).upper()
                quantity = get_user_input("Quantity: ", float)
                
                if symbol and side and quantity:
                    try:
                        order = bot.place_market_order(symbol, side, quantity)
                        print(f"\n✓ Order placed! Order ID: {order['orderId']}")
                    except Exception as e:
                        print(f"\n✗ Error: {str(e)}")
            
            elif choice == 2:  # Limit Order
                print("\n--- LIMIT ORDER ---")
                symbol = get_user_input("Symbol (e.g., BTCUSDT): ", str).upper()
                side = get_user_input("Side (BUY/SELL): ", str).upper()
                quantity = get_user_input("Quantity: ", float)
                price = get_user_input("Price: ", float)
                
                if symbol and side and quantity and price:
                    try:
                        order = bot.place_limit_order(symbol, side, quantity, price)
                        print(f"\n✓ Order placed! Order ID: {order['orderId']}")
                    except Exception as e:
                        print(f"\n✗ Error: {str(e)}")
            
            elif choice == 3:  # Stop-Limit Order
                print("\n--- STOP-LIMIT ORDER ---")
                symbol = get_user_input("Symbol (e.g., BTCUSDT): ", str).upper()
                side = get_user_input("Side (BUY/SELL): ", str).upper()
                quantity = get_user_input("Quantity: ", float)
                price = get_user_input("Limit Price: ", float)
                stop_price = get_user_input("Stop Price: ", float)
                
                if symbol and side and quantity and price and stop_price:
                    try:
                        order = bot.place_stop_limit_order(symbol, side, quantity, price, stop_price)
                        print(f"\n✓ Order placed! Order ID: {order['orderId']}")
                    except Exception as e:
                        print(f"\n✗ Error: {str(e)}")
            
            elif choice == 4:  # Check Order Status
                print("\n--- CHECK ORDER STATUS ---")
                symbol = get_user_input("Symbol: ", str).upper()
                order_id = get_user_input("Order ID: ", int)
                
                if symbol and order_id:
                    try:
                        status = bot.get_order_status(symbol, order_id)
                        print(f"\nOrder Status: {status['status']}")
                        print(f"Details: {json.dumps(status, indent=2)}")
                    except Exception as e:
                        print(f"\n✗ Error: {str(e)}")
            
            elif choice == 5:  # View Open Orders
                print("\n--- OPEN ORDERS ---")
                symbol = input("Symbol (press Enter for all): ").strip().upper() or None
                
                try:
                    orders = bot.get_open_orders(symbol)
                    if orders:
                        print(f"\nFound {len(orders)} open order(s):")
                        for order in orders:
                            print(f"- Order ID: {order['orderId']}, {order['side']} {order['origQty']} {order['symbol']} @ {order.get('price', 'MARKET')}")
                    else:
                        print("\nNo open orders found.")
                except Exception as e:
                    print(f"\n✗ Error: {str(e)}")
            
            elif choice == 6:  # Cancel Order
                print("\n--- CANCEL ORDER ---")
                symbol = get_user_input("Symbol: ", str).upper()
                order_id = get_user_input("Order ID: ", int)
                
                if symbol and order_id:
                    try:
                        bot.cancel_order(symbol, order_id)
                        print(f"\n✓ Order {order_id} cancelled successfully!")
                    except Exception as e:
                        print(f"\n✗ Error: {str(e)}")
            
            elif choice == 7:  # View Account Balance
                try:
                    balance = bot.get_account_balance()
                    print(f"\n--- ACCOUNT BALANCE ---")
                    print(f"Total Wallet Balance: {balance['totalWalletBalance']} USDT")
                    print(f"Available Balance: {balance['availableBalance']} USDT")
                except Exception as e:
                    print(f"\n✗ Error: {str(e)}")
            
            elif choice == 8:  # Exit
                print("\nThank you for using the Trading Bot. Goodbye!")
                break
            
            else:
                print("\nInvalid choice. Please select 1-8.")
    
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        print(f"\n✗ Fatal error: {str(e)}")


if __name__ == "__main__":
    main()