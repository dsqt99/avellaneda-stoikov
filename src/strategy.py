import math

class AvellanedaStoikovStrategy:
    def __init__(self, gamma, sigma, k, T=1.0, dt=0.005, limit_horizon=False):
        """
        Initialize the strategy parameters.
        
        :param gamma: Risk aversion parameter.
        :param sigma: Volatility of the asset.
        :param k: Order book liquidity parameter (intensity decay).
        :param T: Time horizon (normalized).
        :param dt: Time step size.
        :param limit_horizon: Boolean, use limited time horizon logic (T-t) approach.
        """
        self.gamma = gamma
        self.sigma = sigma
        self.k = k
        self.T = T
        self.limit_horizon = limit_horizon
        # Pre-calculated constant for infinite horizon inventory risk buffer
        # This is roughly w from the paper for infinite horizon approximation
        # However, we will calculate r_spread dynamically.

    def calculate_quotes(self, mid_price, inventory, time_left=1.0):
        """
        Calculate optimal bid and ask prices.
        
        :param mid_price: Current mid market price.
        :param inventory: Current inventory position (q).
        :param time_left: Time remaining (T - t), used only if limit_horizon is True.
        :return: (bid_price, ask_price, reservation_price, spread)
        """
        if self.limit_horizon:
            # Limited Horizon Logic
            reservation_price = mid_price - inventory * self.gamma * (self.sigma**2) * time_left
            
            # Spread calculation based on limited horizon formula
            # r_spread = (2 / gamma) * ln(1 + gamma / k) 
            # Note: The paper sometimes simplifies or uses different derivation. 
            # Using the formula from the provided main.py:
            r_spread = (2 / self.gamma) * math.log(1 + self.gamma / self.k)
            
            optimal_ask = reservation_price + r_spread / 2
            optimal_bid = reservation_price - r_spread / 2
            
        else:
            # Infinite Horizon Logic (Approximation)
            # Based on Option B in main.py:
            # w = 0.5 * gamma^2 * sigma^2 * (q_max + 1)^2 ? No, main.py uses a specific inventory bound.
            # Simplified "Symetric" strategy revolves around reservation price:
            # r(s, q) = s - q * gamma * sigma^2
            
            # Often implemented as:
            reservation_price = mid_price - inventory * self.gamma * (self.sigma**2)
            
            # Spread can be constant or dynamic. 
            # main.py "Option B" uses a complex log formula with w.
            # We can use the standard simplified result: spread = gamma * sigma^2 * T + (2/gamma)*ln(1+gamma/k) 
            # or just the spread from limited horizon as a baseline.
            
            # Let's stick to the cleanest approximation for continuous trading:
            # Reserve price shifts by inventory risk.
            # Spread is determined by liquidity 'k' and risk 'gamma'.
            
            r_spread = (2 / self.gamma) * math.log(1 + self.gamma / self.k)
            
            optimal_ask = reservation_price + r_spread / 2
            optimal_bid = reservation_price - r_spread / 2

        return optimal_bid, optimal_ask, reservation_price, r_spread
